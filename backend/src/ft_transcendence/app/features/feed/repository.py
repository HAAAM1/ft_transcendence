from datetime import datetime

from sqlalchemy import and_, func, or_
from sqlalchemy.orm import aliased
from sqlmodel import Session, select

from ft_transcendence.app.features.bookmarks.model import Bookmark
from ft_transcendence.app.features.friends.model import Friendship
from ft_transcendence.app.features.friends.schema import FriendshipStatus
from ft_transcendence.app.features.likes.model import PostLike
from ft_transcendence.app.features.posts.model import Post


def get_accepted_friend_ids(db: Session, account_id: int) -> set[int]:
    friendships = db.exec(
        select(Friendship).where(
            Friendship.status == FriendshipStatus.accepted,
            (Friendship.requester_id == account_id)
            | (Friendship.addressee_id == account_id),
        )
    ).all()
    return {
        friendship.addressee_id
        if friendship.requester_id == account_id
        else friendship.requester_id
        for friendship in friendships
    }


def get_trending_page(
    db: Session,
    cursor: tuple[int, datetime, int, datetime] | None,
    limit: int,
    window_start: datetime,
):
    # Walk recent comments/replies up to their root top-level post so all nested replies count.
    comment_tree = (
        select(
            Post.account_id.label("account_id"),
            Post.id.label("node_id"),
            Post.parent_id.label("parent_id"),
        )
        .where(
            Post.society_id.is_(None),
            Post.parent_id.is_not(None),
            Post.created_at >= window_start,
        )
        .cte(name="comment_tree", recursive=True)
    )
    parent_post = aliased(Post)
    comment_tree = comment_tree.union_all(
        select(
            comment_tree.c.account_id,
            parent_post.id.label("node_id"),
            parent_post.parent_id.label("parent_id"),
        ).join(parent_post, parent_post.id == comment_tree.c.parent_id)
    )

    like_counts = (
        select(
            PostLike.post_id.label("post_id"),
            func.count(PostLike.id).label("like_count"),
        )
        .where(PostLike.created_at >= window_start)
        .group_by(PostLike.post_id)
        .subquery()
    )
    comment_counts = (
        select(
            comment_tree.c.node_id.label("post_id"),
            func.count(func.distinct(comment_tree.c.account_id)).label("comment_count"),
        )
        .where(comment_tree.c.parent_id.is_(None))
        .group_by(comment_tree.c.node_id)
        .subquery()
    )
    bookmark_counts = (
        select(
            Bookmark.post_id.label("post_id"),
            func.count(Bookmark.id).label("bookmark_count"),
        )
        .where(Bookmark.created_at >= window_start)
        .group_by(Bookmark.post_id)
        .subquery()
    )
    engagement_score = (
        (func.coalesce(like_counts.c.like_count, 0) * 2)
        + (func.coalesce(comment_counts.c.comment_count, 0) * 4)
        + (func.coalesce(bookmark_counts.c.bookmark_count, 0) * 2)
    )
    statement = (
        select(Post, engagement_score.label("engagement_score"))
        .outerjoin(like_counts, like_counts.c.post_id == Post.id)
        .outerjoin(comment_counts, comment_counts.c.post_id == Post.id)
        .outerjoin(bookmark_counts, bookmark_counts.c.post_id == Post.id)
        .where(
            Post.society_id.is_(None),
            Post.parent_id.is_(None),
            engagement_score > 0,
        )
    )

    if cursor is not None:
        score, created_at, post_id, _ = cursor
        statement = statement.where(
            or_(
                engagement_score < score,
                and_(
                    engagement_score == score,
                    Post.created_at < created_at,
                ),
                and_(
                    engagement_score == score,
                    Post.created_at == created_at,
                    Post.id < post_id,
                ),
            )
        )

    statement = statement.order_by(
        engagement_score.desc(),
        Post.created_at.desc(),
        Post.id.desc(),
    )
    rows = db.exec(statement.limit(limit + 1)).all()
    return rows[:limit], len(rows) > limit
