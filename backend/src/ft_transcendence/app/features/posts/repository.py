from sqlmodel import Session, select
from sqlalchemy import func

from ft_transcendence.app.features.bookmarks.model import Bookmark
from ft_transcendence.app.features.comments.model import Comment
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.likes.model import PostLike
from ft_transcendence.app.features.profiles.model import Profile


def get_post_page(db: Session, statement, limit: int) -> tuple[list[Post], bool]:
    rows = db.exec(statement.limit(limit + 1)).all()
    return rows[:limit], len(rows) > limit


def get_profiles_by_account_id(db: Session, account_ids: set[int]) -> dict[int, Profile]:
    profiles = db.exec(
        select(Profile).where(Profile.account_id.in_(account_ids))
    ).all()
    return {profile.account_id: profile for profile in profiles}


def get_like_counts(db: Session, post_ids: list[int]) -> dict[int, int]:
    return dict(
        db.exec(
            select(PostLike.post_id, func.count(PostLike.id))
            .where(PostLike.post_id.in_(post_ids))
            .group_by(PostLike.post_id)
        ).all()
    )


def get_comment_counts(db: Session, post_ids: list[int]) -> dict[int, int]:
    return dict(
        db.exec(
            select(Comment.post_id, func.count(Comment.id))
            .where(Comment.post_id.in_(post_ids))
            .group_by(Comment.post_id)
        ).all()
    )


def get_liked_post_ids(db: Session, post_ids: list[int], account_id: int) -> set[int]:
    return set(
        db.exec(
            select(PostLike.post_id).where(
                PostLike.post_id.in_(post_ids),
                PostLike.account_id == account_id,
            )
        ).all()
    )


def get_bookmarked_post_ids(db: Session, post_ids: list[int], account_id: int) -> set[int]:
    return set(
        db.exec(
            select(Bookmark.post_id).where(
                Bookmark.post_id.in_(post_ids),
                Bookmark.account_id == account_id,
            )
        ).all()
    )
