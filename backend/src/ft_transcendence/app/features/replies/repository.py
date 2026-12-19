from sqlmodel import Session, select

from ft_transcendence.app.features.authorization.model import Role
from ft_transcendence.app.features.comments.model import Comment
from ft_transcendence.app.features.profiles.model import Profile
from ft_transcendence.app.features.replies.model import Reply


def get_comment(db: Session, comment_id: int) -> Comment | None:
    return db.get(Comment, comment_id)


def get_profile(db: Session, account_id: int) -> Profile | None:
    return db.get(Profile, account_id)


def get_reply(db: Session, reply_id: int) -> Reply | None:
    return db.get(Reply, reply_id)


def get_role(db: Session, role_id: int) -> Role | None:
    return db.get(Role, role_id)


def add_reply(db: Session, reply: Reply) -> Reply:
    db.add(reply)
    db.commit()
    db.refresh(reply)
    return reply


def delete_reply(db: Session, reply: Reply) -> None:
    db.delete(reply)
    db.commit()


def get_replies_page(
    db: Session,
    comment_id: int,
    cursor_clause,
    limit: int,
) -> tuple[list[Reply], bool]:
    statement = select(Reply).where(Reply.comment_id == comment_id)
    if cursor_clause is not None:
        statement = statement.where(cursor_clause)
    statement = statement.order_by(
        Reply.creation_date.asc(),
        Reply.id.asc(),
    )
    rows = db.exec(statement.limit(limit + 1)).all()
    return rows[:limit], len(rows) > limit


def get_profiles_by_account_id(db: Session, account_ids: set[int]) -> dict[int, Profile]:
    profiles = db.exec(
        select(Profile).where(Profile.account_id.in_(account_ids))
    ).all()
    return {profile.account_id: profile for profile in profiles}
