from collections.abc import Sequence

from fastapi import HTTPException, status
from sqlalchemy import and_, or_
from sqlmodel import Session, select

from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor
from ft_transcendence.app.core.database import ADMIN_ROLE_NAME
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.posts import repository
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.posts.schema import (
    PaginatedPosts,
    PostAuthorRead,
    PostCreate,
    PostRead,
)
from ft_transcendence.app.features.uploads.model import UploadedFile
from ft_transcendence.app.features.uploads.service import save_post_image
from ft_transcendence.app.features.societies.model import Society, SocietyMember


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
    if cursor is not None:
        cursor_created_at, cursor_id = decode_cursor(cursor)
        statement = statement.where(
            or_(
                Post.created_at < cursor_created_at,
                and_(Post.created_at == cursor_created_at, Post.id < cursor_id),
            )
        )

    statement = statement.order_by(Post.created_at.desc(), Post.id.desc())
    posts, has_next = repository.get_post_page(db, statement, limit)
    next_cursor = None
    if has_next:
        last_post = posts[-1]
        next_cursor = encode_cursor(last_post.created_at, last_post.id)

    return PaginatedPosts(
        posts=build_post_reads(db, posts, current_account_id),
        cursor=next_cursor,
    )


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

    comment = Post(
        account_id=account_id,
        parent_id=parent.id,
        society_id=parent.society_id,
        content=payload.content,
    )
    if payload.file is not None:
        comment.attachment = UploadedFile(path=str(save_post_image(payload.file)))
    new_comment = repository.save_post(db, comment)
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
