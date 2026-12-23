from datetime import datetime

from sqlalchemy import func, tuple_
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


def _recent_reaction_counts(model, count_label: str, window_start: datetime):
    return (
        select(
            model.post_id.label("post_id"),
            func.count(model.id).label(count_label),
        )
        .where(model.created_at >= window_start)
        .group_by(model.post_id)
        .subquery()
    )


def _recent_comment_counts(window_start: datetime):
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
    return (
        select(
            comment_tree.c.node_id.label("post_id"),
            func.count(func.distinct(comment_tree.c.account_id)).label("comment_count"),
        )
        .where(comment_tree.c.parent_id.is_(None))
        .group_by(comment_tree.c.node_id)
        .subquery()
    )


def get_trending_page(
    db: Session,
    cursor: tuple[int, datetime, int, datetime] | None,
    limit: int,
    window_start: datetime,
):
    like_counts = _recent_reaction_counts(PostLike, "like_count", window_start)
    bookmark_counts = _recent_reaction_counts(Bookmark, "bookmark_count", window_start)
    comment_counts = _recent_comment_counts(window_start)

    engagement_score = (
        func.coalesce(like_counts.c.like_count, 0)
        + func.coalesce(bookmark_counts.c.bookmark_count, 0)
        + (func.coalesce(comment_counts.c.comment_count, 0) * 2)
    )
    statement = (
        select(Post, engagement_score.label("engagement_score"))
        .outerjoin(like_counts, like_counts.c.post_id == Post.id)
        .outerjoin(bookmark_counts, bookmark_counts.c.post_id == Post.id)
        .outerjoin(comment_counts, comment_counts.c.post_id == Post.id)
        .where(
            Post.society_id.is_(None),
            Post.parent_id.is_(None),
            engagement_score > 0,
        )
    )

    if cursor is not None:
        score, created_at, post_id, _ = cursor
        statement = statement.where(
            tuple_(engagement_score, Post.created_at, Post.id)
            < (score, created_at, post_id)
        )

    statement = statement.order_by(
        engagement_score.desc(),
        Post.created_at.desc(),
        Post.id.desc(),
    )
    rows = db.exec(statement.limit(limit + 1)).all()
    return rows[:limit], len(rows) > limit
