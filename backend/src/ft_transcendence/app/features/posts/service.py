from collections.abc import Sequence

from fastapi import HTTPException, status
from sqlalchemy import and_, or_
from sqlmodel import Session

from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor
from ft_transcendence.app.features.posts import repository
from ft_transcendence.app.features.posts.schema import PaginatedPosts, PostAuthorRead, PostRead
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.profiles.model import Profile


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
