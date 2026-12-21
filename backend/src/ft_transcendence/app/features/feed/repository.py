from datetime import datetime

from sqlalchemy import and_, func, or_
from sqlalchemy.orm import aliased
from sqlmodel import Session, select

from ft_transcendence.app.features.friends.model import Friendship
from ft_transcendence.app.features.friends.schema import FriendshipStatus
from ft_transcendence.app.features.likes.model import PostLike
from ft_transcendence.app.features.posts.model import Post, PostDepth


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
    comment_post = aliased(Post)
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
            comment_post.parent_id.label("post_id"),
            func.count(func.distinct(comment_post.account_id)).label("comment_count"),
        )
        .where(
            comment_post.depth == PostDepth.COMMENT,
            comment_post.created_at >= window_start,
        )
        .group_by(comment_post.parent_id)
        .subquery()
    )
    engagement_score = (
        func.coalesce(like_counts.c.like_count, 0)
        + (func.coalesce(comment_counts.c.comment_count, 0) * 2)
    )
    statement = (
        select(Post, engagement_score.label("engagement_score"))
        .outerjoin(like_counts, like_counts.c.post_id == Post.id)
        .outerjoin(comment_counts, comment_counts.c.post_id == Post.id)
        .where(
            Post.society_id.is_(None),
            Post.depth == PostDepth.POST,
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
