from collections.abc import Sequence

from fastapi import HTTPException, status
from sqlalchemy import and_, or_
from sqlmodel import Session, select

from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor
from ft_transcendence.app.core.database import ADMIN_ROLE_NAME
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.posts import repository
from ft_transcendence.app.features.posts.model import Post, PostDepth
from ft_transcendence.app.features.posts.schema import (
    PaginatedPosts,
    PostAuthorRead,
    PostRead,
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
                depth=post.depth,
            )
        )
    return results


def paginate_posts(
    db: Session,
    statement,
    current_account_id: int,
    cursor: str | None,
    limit: int,
    *,
    ascending: bool = False,
) -> PaginatedPosts:
    """Apply keyset pagination and hydrate the returned posts."""
    if cursor is not None:
        cursor_created_at, cursor_id = decode_cursor(cursor)
        if ascending:
            statement = statement.where(
                or_(
                    Post.created_at > cursor_created_at,
                    and_(Post.created_at == cursor_created_at, Post.id > cursor_id),
                )
            )
        else:
            statement = statement.where(
                or_(
                    Post.created_at < cursor_created_at,
                    and_(Post.created_at == cursor_created_at, Post.id < cursor_id),
                )
            )

    if ascending:
        statement = statement.order_by(Post.created_at.asc(), Post.id.asc())
    else:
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
    expected_depth: int | None = None,
    not_found_detail: str = "Post not found",
) -> Post:
    """Fetch a post, optionally validate its depth, and enforce private-society access."""
    post = repository.get_post(db, post_id)
    if post is None or (expected_depth is not None and post.depth != expected_depth):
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


def resolve_parent_post(
    db: Session,
    parent_id: int,
    current_account_id: int,
    *,
    society_id: int | None = None,
) -> tuple[int, int | None]:
    """Validate a parent post for direct creation and return (child_depth, society_id)."""
    parent = require_post_access(db, parent_id, current_account_id)
    if society_id is not None and parent.society_id != society_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )
    if parent.depth >= PostDepth.REPLY:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot reply to a reply",
        )
    return parent.depth + 1, parent.society_id


def _require_child_post(
    db: Session,
    parent_id: int,
    child_id: int,
    current_account_id: int,
    *,
    expected_parent_depth: int,
    parent_not_found_detail: str = "Post not found",
    child_not_found_detail: str = "Comment not found",
) -> Post:
    require_post_access(
        db,
        parent_id,
        current_account_id,
        expected_depth=expected_parent_depth,
        not_found_detail=parent_not_found_detail,
    )
    child = repository.get_post(db, child_id)
    if (
        child is None
        or child.parent_id != parent_id
        or child.depth != expected_parent_depth + 1
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=child_not_found_detail,
        )
    return child


def create_child_post(
    db: Session,
    parent_id: int,
    account_id: int,
    content: str,
    *,
    expected_parent_depth: int,
    parent_not_found_detail: str = "Post not found",
) -> PostRead:
    """Create a comment (depth 1) or reply (depth 2) under an accessible parent post."""
    parent = require_post_access(
        db,
        parent_id,
        account_id,
        expected_depth=expected_parent_depth,
        not_found_detail=parent_not_found_detail,
    )
    profile = repository.get_profile(db, account_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    new_post = repository.save_post(
        db,
        Post(
            account_id=account_id,
            parent_id=parent.id,
            depth=parent.depth + 1,
            society_id=parent.society_id,
            content=content,
        ),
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
        society_id=new_post.society_id,
        parent_id=new_post.parent_id,
        depth=new_post.depth,
    )


def list_child_posts(
    db: Session,
    parent_id: int,
    current_account_id: int,
    cursor: str | None,
    limit: int,
    *,
    ascending: bool = False,
    expected_parent_depth: int,
    parent_not_found_detail: str = "Post not found",
) -> PaginatedPosts:
    """Paginate direct comments or replies of an accessible parent post."""
    require_post_access(
        db,
        parent_id,
        current_account_id,
        expected_depth=expected_parent_depth,
        not_found_detail=parent_not_found_detail,
    )
    statement = select(Post).where(
        Post.parent_id == parent_id,
        Post.depth == expected_parent_depth + 1,
    )
    return paginate_posts(
        db,
        statement,
        current_account_id,
        cursor,
        limit,
        ascending=ascending,
    )


def get_child_post(
    db: Session,
    parent_id: int,
    child_id: int,
    current_account_id: int,
    *,
    expected_parent_depth: int,
    parent_not_found_detail: str = "Post not found",
    child_not_found_detail: str = "Comment not found",
) -> PostRead:
    """Retrieve a single child post belonging to the specified parent."""
    child = _require_child_post(
        db,
        parent_id,
        child_id,
        current_account_id,
        expected_parent_depth=expected_parent_depth,
        parent_not_found_detail=parent_not_found_detail,
        child_not_found_detail=child_not_found_detail,
    )
    return build_post_reads(db, [child], current_account_id)[0]


def delete_child_post(
    db: Session,
    parent_id: int,
    child_id: int,
    current_account: Account,
    *,
    expected_parent_depth: int,
    parent_not_found_detail: str = "Post not found",
    child_not_found_detail: str = "Comment not found",
    forbidden_detail: str = "You cannot delete another account's comment",
) -> None:
    """Delete a child post if owned by the caller or a site admin."""
    child = _require_child_post(
        db,
        parent_id,
        child_id,
        current_account.id,
        expected_parent_depth=expected_parent_depth,
        parent_not_found_detail=parent_not_found_detail,
        child_not_found_detail=child_not_found_detail,
    )
    if child.account_id != current_account.id:
        role = (
            repository.get_role(db, current_account.role_id)
            if current_account.role_id is not None
            else None
        )
        if role is None or role.name != ADMIN_ROLE_NAME:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=forbidden_detail,
            )

    repository.delete_post(db, child)
