from fastapi import HTTPException, status
from sqlalchemy import and_, or_
from sqlmodel import Session

from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor
from ft_transcendence.app.core.database import ADMIN_ROLE_NAME
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.societies import repository
from ft_transcendence.app.features.societies.model import (
    Society,
    SocietyMember,
    SocietyRole,
)


def require_society(db: Session, society_id: int) -> Society:
    society = repository.get_society(db, society_id)
    if society is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Society not found",
        )
    return society


def require_membership(db: Session, society_id: int, account_id: int) -> SocietyMember:
    member = repository.get_member(db, society_id, account_id)
    if member is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must be a member of this society",
        )
    return member


def require_roles(
    db: Session,
    society_id: int,
    account_id: int,
    allowed_roles: set[SocietyRole],
) -> SocietyMember:
    member = require_membership(db, society_id, account_id)
    if member.role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient society role",
        )
    return member


def is_global_admin(db: Session, account: Account) -> bool:
    if account.role_id is None:
        return False
    role = repository.get_role(db, account.role_id)
    return role is not None and role.name == ADMIN_ROLE_NAME


def build_cursor_clause(
    cursor: str | None,
    timestamp_col,
    id_col,
    *,
    ascending: bool = False,
):
    if cursor is None:
        return None
    cursor_ts, cursor_id = decode_cursor(cursor)
    if ascending:
        return or_(
            timestamp_col > cursor_ts,
            and_(timestamp_col == cursor_ts, id_col > cursor_id),
        )
    return or_(
        timestamp_col < cursor_ts,
        and_(timestamp_col == cursor_ts, id_col < cursor_id),
    )


def encode_next_cursor(items, has_next: bool, timestamp_attr: str) -> str | None:
    if not has_next or not items:
        return None
    last_item = items[-1]
    return encode_cursor(getattr(last_item, timestamp_attr), last_item.id)
