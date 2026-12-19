from sqlalchemy import func
from sqlmodel import Session, select

from ft_transcendence.app.features.authorization.model import Role
from ft_transcendence.app.features.comments.model import Comment
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.profiles.model import Profile
from ft_transcendence.app.features.replies.model import Reply


def get_post(db: Session, post_id: int) -> Post | None:
    return db.get(Post, post_id)


def get_profile(db: Session, account_id: int) -> Profile | None:
    return db.get(Profile, account_id)


def get_comment(db: Session, comment_id: int) -> Comment | None:
    return db.get(Comment, comment_id)


def get_role(db: Session, role_id: int) -> Role | None:
    return db.get(Role, role_id)


def add_comment(db: Session, comment: Comment) -> Comment:
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def delete_comment(db: Session, comment: Comment) -> None:
    db.delete(comment)
    db.commit()


def get_comments_page(
    db: Session,
    post_id: int,
    cursor_clause,
    limit: int,
) -> tuple[list[Comment], bool]:
    statement = select(Comment).where(Comment.post_id == post_id)
    if cursor_clause is not None:
        statement = statement.where(cursor_clause)
    statement = statement.order_by(
        Comment.creation_date.desc(),
        Comment.id.desc(),
    )
    rows = db.exec(statement.limit(limit + 1)).all()
    return rows[:limit], len(rows) > limit


def get_profiles_by_account_id(db: Session, account_ids: set[int]) -> dict[int, Profile]:
    profiles = db.exec(
        select(Profile).where(Profile.account_id.in_(account_ids))
    ).all()
    return {profile.account_id: profile for profile in profiles}


def get_reply_counts(db: Session, comment_ids: list[int]) -> dict[int, int]:
    return dict(
        db.exec(
            select(Reply.comment_id, func.count(Reply.id))
            .where(Reply.comment_id.in_(comment_ids))
            .group_by(Reply.comment_id)
        ).all()
    )
