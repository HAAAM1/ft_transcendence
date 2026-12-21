from sqlalchemy import func
from sqlmodel import Session, select

from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.authorization.model import Role
from ft_transcendence.app.features.posts.model import Post, PostDepth
from ft_transcendence.app.features.profiles.model import Profile
from ft_transcendence.app.features.societies.model import (
    Society,
    SocietyMember,
    SocietyMessage,
)


def get_society(db: Session, society_id: int) -> Society | None:
    return db.get(Society, society_id)


def get_society_by_name_ci(
    db: Session,
    name: str,
    exclude_id: int | None = None,
) -> Society | None:
    statement = select(Society).where(func.lower(Society.name) == name.lower())
    if exclude_id is not None:
        statement = statement.where(Society.id != exclude_id)
    return db.exec(statement).first()


def create_society_with_owner(
    db: Session,
    society: Society,
    owner_id: int,
) -> Society:
    db.add(society)
    db.flush()
    owner_membership = SocietyMember(
        society_id=society.id,
        account_id=owner_id,
        role="owner",
    )
    db.add(owner_membership)
    db.commit()
    db.refresh(society)
    return society


def save_society(db: Session, society: Society) -> Society:
    db.add(society)
    db.commit()
    db.refresh(society)
    return society


def delete_society(db: Session, society: Society) -> None:
    db.delete(society)
    db.commit()


def get_societies_page(
    db: Session,
    q: str | None,
    cursor_clause,
    limit: int,
    public_only: bool = False,
) -> tuple[list[Society], bool]:
    statement = select(Society)
    if public_only:
        statement = statement.where(Society.is_public.is_(True))
    if q:
        escaped_q = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        statement = statement.where(Society.name.ilike(f"%{escaped_q}%", escape="\\"))
    if cursor_clause is not None:
        statement = statement.where(cursor_clause)
    statement = statement.order_by(Society.created_at.desc(), Society.id.desc())
    rows = db.exec(statement.limit(limit + 1)).all()
    return rows[:limit], len(rows) > limit


def get_my_societies_page(
    db: Session,
    account_id: int,
    cursor_clause,
    limit: int,
) -> tuple[list[Society], bool]:
    statement = (
        select(Society)
        .join(SocietyMember, SocietyMember.society_id == Society.id)
        .where(SocietyMember.account_id == account_id)
    )
    if cursor_clause is not None:
        statement = statement.where(cursor_clause)
    statement = statement.order_by(Society.created_at.desc(), Society.id.desc())
    rows = db.exec(statement.limit(limit + 1)).all()
    return rows[:limit], len(rows) > limit


def get_member_counts(db: Session, society_ids: list[int]) -> dict[int, int]:
    return dict(
        db.exec(
            select(SocietyMember.society_id, func.count(SocietyMember.id))
            .where(SocietyMember.society_id.in_(society_ids))
            .group_by(SocietyMember.society_id)
        ).all()
    )


def get_post_counts(db: Session, society_ids: list[int]) -> dict[int, int]:
    return dict(
        db.exec(
            select(Post.society_id, func.count(Post.id))
            .where(Post.society_id.in_(society_ids), Post.depth == PostDepth.POST)
            .group_by(Post.society_id)
        ).all()
    )


def get_my_roles(db: Session, society_ids: list[int], account_id: int) -> dict[int, str]:
    rows = db.exec(
        select(SocietyMember.society_id, SocietyMember.role).where(
            SocietyMember.society_id.in_(society_ids),
            SocietyMember.account_id == account_id,
        )
    ).all()
    return dict(rows)


def get_account(db: Session, account_id: int) -> Account | None:
    return db.get(Account, account_id)


def get_role(db: Session, role_id: int) -> Role | None:
    return db.get(Role, role_id)


def get_profile(db: Session, account_id: int) -> Profile | None:
    return db.get(Profile, account_id)


def get_profiles_by_account_id(db: Session, account_ids: set[int]) -> dict[int, Profile]:
    profiles = db.exec(
        select(Profile).where(Profile.account_id.in_(account_ids))
    ).all()
    return {profile.account_id: profile for profile in profiles}


def get_member(db: Session, society_id: int, account_id: int) -> SocietyMember | None:
    return db.exec(
        select(SocietyMember).where(
            SocietyMember.society_id == society_id,
            SocietyMember.account_id == account_id,
        )
    ).first()


def save_member(db: Session, member: SocietyMember) -> SocietyMember:
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


def transfer_ownership(
    db: Session,
    society: Society,
    current_owner_member: SocietyMember,
    new_owner_member: SocietyMember,
) -> SocietyMember:
    society.owner_id = new_owner_member.account_id
    current_owner_member.role = "member"
    new_owner_member.role = "owner"
    db.add(society)
    db.add(current_owner_member)
    db.add(new_owner_member)
    db.commit()
    db.refresh(new_owner_member)
    return new_owner_member


def delete_member(db: Session, member: SocietyMember) -> None:
    db.delete(member)
    db.commit()


def get_members_page(
    db: Session,
    society_id: int,
    cursor_clause,
    limit: int,
) -> tuple[list[SocietyMember], bool]:
    statement = select(SocietyMember).where(SocietyMember.society_id == society_id)
    if cursor_clause is not None:
        statement = statement.where(cursor_clause)
    statement = statement.order_by(SocietyMember.joined_at.asc(), SocietyMember.id.asc())
    rows = db.exec(statement.limit(limit + 1)).all()
    return rows[:limit], len(rows) > limit


def list_society_posts_statement(society_id: int):
    return select(Post).where(Post.society_id == society_id, Post.depth == PostDepth.POST)


def get_society_post(db: Session, society_id: int, post_id: int) -> Post | None:
    return db.exec(
        select(Post).where(
            Post.id == post_id,
            Post.society_id == society_id,
        )
    ).first()


def save_post(db: Session, post: Post) -> Post:
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


def delete_post(db: Session, post: Post) -> None:
    db.delete(post)
    db.commit()


def save_message(db: Session, message: SocietyMessage) -> SocietyMessage:
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


def get_message(db: Session, society_id: int, message_id: int) -> SocietyMessage | None:
    return db.exec(
        select(SocietyMessage).where(
            SocietyMessage.id == message_id,
            SocietyMessage.society_id == society_id,
        )
    ).first()


def delete_message(db: Session, message: SocietyMessage) -> None:
    db.delete(message)
    db.commit()


def get_messages_page(
    db: Session,
    society_id: int,
    cursor_clause,
    limit: int,
) -> tuple[list[SocietyMessage], bool]:
    statement = select(SocietyMessage).where(SocietyMessage.society_id == society_id)
    if cursor_clause is not None:
        statement = statement.where(cursor_clause)
    statement = statement.order_by(
        SocietyMessage.created_at.desc(),
        SocietyMessage.id.desc(),
    )
    rows = db.exec(statement.limit(limit + 1)).all()
    return rows[:limit], len(rows) > limit
