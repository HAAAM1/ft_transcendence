from collections.abc import Sequence
from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import or_
from sqlmodel import Session, select

from ft_transcendence.app.common.pagination import (
    build_cursor_clause,
    encode_next_cursor,
)
from ft_transcendence.app.core.database import ADMIN_ROLE_NAME
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.notifications.service import notify
from ft_transcendence.app.features.posts import repository
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.posts.schema import (
    PaginatedPosts,
    PostAuthorRead,
    PostCreate,
    PostRead,
)
from ft_transcendence.app.features.societies.model import Society, SocietyMember
from ft_transcendence.app.features.uploads.model import UploadedFile
from ft_transcendence.app.features.uploads.service import save_post_image


def filter_visible_posts(statement, current_account_id: int):
    """Restrict a Post query to posts visible to current_account_id."""
    public_society_ids = select(Society.id).where(Society.is_public.is_(True))
    member_society_ids = select(SocietyMember.society_id).where(
        SocietyMember.account_id == current_account_id
    )
    return statement.where(
        or_(
            Post.society_id.is_(None),
            Post.society_id.in_(public_society_ids),
            Post.society_id.in_(member_society_ids),
        )
    )


def build_post_reads(
    db: Session,
    posts: Sequence[Post],
    current_account_id: int,
) -> list[PostRead]:
    """Hydrate post rows with author and engagement data in batched queries."""
    if not posts:
        return []

    post_ids = [post.id for post in posts]
    account_ids = {post.account_id for post in posts}
    profiles_by_account_id = repository.get_profiles_by_account_id(db, account_ids)
    like_counts = repository.get_like_counts(db, post_ids)
    comment_counts = repository.get_comment_counts(db, post_ids)
    liked_post_ids = repository.get_liked_post_ids(db, post_ids, current_account_id)
    bookmarked_post_ids = repository.get_bookmarked_post_ids(db, post_ids, current_account_id)

    results: list[PostRead] = []
    for post in posts:
        profile = profiles_by_account_id.get(post.account_id)
        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found",
            )
        results.append(
            PostRead(
                id=post.id,
                content=post.content,
                created_at=post.created_at,
                attachment_url=post.attachment_url,
                author=PostAuthorRead(
                    account_id=profile.account_id,
                    display_name=profile.display_name,
                    avatar_url=profile.avatar_url,
                ),
                like_count=like_counts.get(post.id, 0),
                comment_count=comment_counts.get(post.id, 0),
                liked_by_me=post.id in liked_post_ids,
                bookmarked_by_me=post.id in bookmarked_post_ids,
                society_id=post.society_id,
                society_name=post.society_name,
                parent_id=post.parent_id,
            )
        )
    return results


def paginate_posts(
    db: Session,
    statement,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedPosts:
    """Apply newest-first keyset pagination and hydrate the returned posts."""
    cursor_clause = build_cursor_clause(cursor, Post.created_at, Post.id)
    if cursor_clause is not None:
        statement = statement.where(cursor_clause)

    statement = statement.order_by(Post.created_at.desc(), Post.id.desc())
    posts, has_next = repository.get_post_page(db, statement, limit)

    return PaginatedPosts(
        posts=build_post_reads(db, posts, current_account_id),
        cursor=encode_next_cursor(posts, has_next),
    )


def save_post_with_attachment(
    db: Session,
    post: Post,
    file: UploadFile | None,
) -> Post:
    """Save a post (and optional image), deleting the file if the DB save fails."""
    path: Path | None = None
    if file is not None:
        path = save_post_image(file)
        post.attachment = UploadedFile(path=str(path))
    try:
        return repository.save_post(db, post)
    except Exception:
        db.rollback()
        if path is not None:
            path.unlink(missing_ok=True)
        raise


def create_account_post(
    db: Session,
    account_id: int,
    current_account_id: int,
    payload: PostCreate,
) -> PostRead:
    """Create a top-level post for the authenticated account."""
    if current_account_id != account_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot create a post for another account",
        )

    profile = repository.get_profile(db, current_account_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    new_post = save_post_with_attachment(
        db,
        Post(account_id=current_account_id, content=payload.content),
        payload.file,
    )
    return PostRead(
        id=new_post.id,
        content=new_post.content,
        created_at=new_post.created_at,
        attachment_url=new_post.attachment_url,
        author=PostAuthorRead(
            account_id=profile.account_id,
            display_name=profile.display_name,
            avatar_url=profile.avatar_url,
        ),
        like_count=0,
        comment_count=0,
        liked_by_me=False,
        bookmarked_by_me=False,
    )


def list_account_posts(
    db: Session,
    account_id: int,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedPosts:
    """List top-level non-society posts authored by account_id."""
    if repository.get_account(db, account_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    statement = repository.list_account_posts_statement(account_id)
    return paginate_posts(db, statement, current_account_id, cursor, limit)


def list_account_comments(
    db: Session,
    account_id: int,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedPosts:
    statement = filter_visible_posts(
        select(Post).where(Post.account_id == account_id, Post.parent_id.is_not(None)),
        current_account_id,
    )
    return paginate_posts(db, statement, current_account_id, cursor, limit)


def search_posts(
    db: Session,
    query: str,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedPosts:
    """Search top-level public posts by content keyword with cursor pagination."""
    statement = repository.search_public_posts_statement(query)
    return paginate_posts(db, statement, current_account_id, cursor, limit)


def get_post_detail(
    db: Session,
    post_id: int,
    current_account_id: int,
) -> PostRead:
    """Retrieve a single post or comment by ID after access verification."""
    post = require_post_access(db, post_id, current_account_id)
    return build_post_reads(db, [post], current_account_id)[0]


def delete_post_by_id(
    db: Session,
    post_id: int,
    current_account: Account,
) -> None:
    """Delete a post or comment if owned by the caller or a site admin."""
    post = repository.get_post(db, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    if post.account_id != current_account.id:
        role = (
            repository.get_role(db, current_account.role_id)
            if current_account.role_id is not None
            else None
        )
        if role is None or role.name != ADMIN_ROLE_NAME:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot delete another account's post",
            )

    repository.delete_post(db, post)


def get_post_attachment_path(db: Session, post_id: int, current_account_id: int) -> Path:
    """Return the attachment only if the viewer can read the post or comment."""
    post = require_post_access(db, post_id, current_account_id)
    if post.attachment is None or post.attachment.deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attachment not found",
        )

    path = Path(post.attachment.path)
    if not path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attachment not found",
        )

    return path


def require_post_access(
    db: Session,
    post_id: int,
    current_account_id: int,
    *,
    not_found_detail: str = "Post not found",
) -> Post:
    """Fetch a post and enforce private-society membership when applicable."""
    post = repository.get_post(db, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=not_found_detail,
        )
    if post.society_id is not None:
        society = repository.get_society(db, post.society_id)
        if society is not None and not society.is_public:
            membership = repository.get_society_member(
                db,
                society.id,
                current_account_id,
            )
            if membership is None:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You must be a member of this private society to view its posts",
                )
    return post


def _require_child_comment(
    db: Session,
    post_id: int,
    comment_id: int,
    current_account_id: int,
) -> Post:
    require_post_access(db, post_id, current_account_id)
    comment = repository.get_post(db, comment_id)
    if comment is None or comment.parent_id != post_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found",
        )
    return comment


def create_comment(
    db: Session,
    post_id: int,
    account_id: int,
    payload: PostCreate,
) -> PostRead:
    """Create a comment under any accessible post or comment."""
    parent = require_post_access(db, post_id, account_id)
    profile = repository.get_profile(db, account_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    new_comment = save_post_with_attachment(
        db,
        Post(
            account_id=account_id,
            parent_id=parent.id,
            society_id=parent.society_id,
            content=payload.content,
        ),
        payload.file,
    )
    if parent.account_id != account_id:
        notify(
            db, parent.account_id, "comment", profile.display_name,
            "Commented on your post.", actor_id=account_id, target_id=parent.id,
        )
    return PostRead(
        id=new_comment.id,
        content=new_comment.content,
        created_at=new_comment.created_at,
        attachment_url=new_comment.attachment_url,
        author=PostAuthorRead(
            account_id=profile.account_id,
            display_name=profile.display_name,
            avatar_url=profile.avatar_url,
        ),
        like_count=0,
        comment_count=0,
        liked_by_me=False,
        bookmarked_by_me=False,
        society_id=new_comment.society_id,
        society_name=parent.society_name,
        parent_id=new_comment.parent_id,
    )


def list_comments(
    db: Session,
    post_id: int,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedPosts:
    """Paginate direct comments on an accessible post or comment."""
    require_post_access(db, post_id, current_account_id)
    statement = select(Post).where(Post.parent_id == post_id)
    return paginate_posts(db, statement, current_account_id, cursor, limit)


def get_comment(
    db: Session,
    post_id: int,
    comment_id: int,
    current_account_id: int,
) -> PostRead:
    """Retrieve a single comment belonging to the specified parent post."""
    comment = _require_child_comment(db, post_id, comment_id, current_account_id)
    return build_post_reads(db, [comment], current_account_id)[0]


def delete_comment(
    db: Session,
    post_id: int,
    comment_id: int,
    current_account: Account,
) -> None:
    """Delete a comment if owned by the caller or a site admin."""
    comment = _require_child_comment(db, post_id, comment_id, current_account.id)
    if comment.account_id != current_account.id:
        role = (
            repository.get_role(db, current_account.role_id)
            if current_account.role_id is not None
            else None
        )
        if role is None or role.name != ADMIN_ROLE_NAME:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot delete another account's comment",
            )

    repository.delete_post(db, comment)
