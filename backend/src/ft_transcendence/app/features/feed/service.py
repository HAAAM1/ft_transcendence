from datetime import timedelta

from sqlmodel import Session, select

from ft_transcendence.app.common.pagination import (
    decode_ranked_cursor,
    encode_ranked_cursor,
)
from ft_transcendence.app.features.feed import repository
from ft_transcendence.app.features.posts.service import build_post_reads, paginate_posts
from ft_transcendence.app.features.posts.schema import PaginatedPosts
from ft_transcendence.app.features.posts.model import Post, PostDepth
from ft_transcendence.app.common.utils import time_now


def get_friends_posts(
    db: Session,
    account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedPosts:
    friend_ids = repository.get_accepted_friend_ids(db, account_id)
    if not friend_ids:
        return PaginatedPosts(posts=[], cursor=None)
    statement = select(Post).where(
        Post.account_id.in_(friend_ids),
        Post.society_id.is_(None),
        Post.depth == PostDepth.POST,
    )
    return paginate_posts(db, statement, account_id, cursor, limit)


def get_trending_posts(
    db: Session,
    account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedPosts:
    if cursor is None:
        window_start = time_now() - timedelta(hours=48)
        cursor_data = None
    else:
        cursor_data = decode_ranked_cursor(cursor)
        window_start = cursor_data[3]

    rows, has_next = repository.get_trending_page(
        db,
        cursor_data,
        limit,
        window_start,
    )
    posts = [post for post, _ in rows]
    next_cursor = None
    if has_next:
        last_post, score = rows[-1]
        next_cursor = encode_ranked_cursor(
            int(score),
            last_post.created_at,
            last_post.id,
            window_start,
        )
    return PaginatedPosts(
        posts=build_post_reads(db, posts, account_id),
        cursor=next_cursor,
    )
