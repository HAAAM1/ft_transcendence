from collections.abc import Generator
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, status
from sqlmodel import Session, select

from ft_transcendence.app.common.permissions import get_account_permissions
from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.core.config import get_settings
from ft_transcendence.app.core.database import get_session
from ft_transcendence.app.core.security import hash_token
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.auth.model import AuthSession


def get_db() -> Generator[Session]:
    with get_session() as session:
        yield session


SessionDep = Annotated[Session, Depends(get_db)]
SessionTokenCookie = Annotated[
    str | None,
    Cookie(alias=get_settings().session_cookie_name),
]


def get_current_session(
    db: SessionDep,
    session_token: SessionTokenCookie = None,
) -> AuthSession:
    if session_token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    token_hash = hash_token(session_token)
    statement = select(AuthSession).where(AuthSession.token_hash == token_hash)
    auth_session = db.exec(statement).first()
    if auth_session is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid session",
        )

    if auth_session.expires_at <= time_now():
        db.delete(auth_session)
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired",
        )

    return auth_session


AuthenticatedSessionDep = Annotated[AuthSession, Depends(get_current_session)]


def get_current_account(
    auth_session: AuthenticatedSessionDep,
    db: SessionDep,
) -> Account:
    account = db.get(Account, auth_session.account_id)
    if account is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account not found",
        )

    return account


CurrentAccountDep = Annotated[Account, Depends(get_current_account)]


def get_current_account_permissions(
    account: CurrentAccountDep,
    db: SessionDep,
) -> set[str]:
    return get_account_permissions(account, db)


def require_permission(permission: str):
    def permission_checker(
        permissions: Annotated[
            set[str],
            Depends(get_current_account_permissions),
        ],
    ) -> None:
        if permission not in permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied",
            )

    return permission_checker
