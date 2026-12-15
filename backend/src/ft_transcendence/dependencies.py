from collections.abc import Generator
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, status
from sqlmodel import Session, select
from ft_transcendence.services import geoip
from ft_transcendence.database import database
from ft_transcendence.models.account import Account
from ft_transcendence.models.session_location import  SessionLocation , LocationStatus
from ft_transcendence.models.session import AuthSession
from ft_transcendence.utils import time_now
from ft_transcendence.utils.permissions import get_account_permissions
from ft_transcendence.utils.security import hash_session_token

from ft_transcendence.database import get_session
def get_db() -> Generator[Session]:
    with get_session() as session:
        yield session


SessionDep = Annotated[Session, Depends(get_db)]
SessionTokenCookie = Annotated[str | None, Cookie(alias="session_id")]


def get_current_session(
    db: SessionDep,
    session_token: SessionTokenCookie = None,
) -> AuthSession:
    if session_token is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )

    token_hash = hash_session_token(session_token)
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


def set_location(
        client_ip: str,
        db : SessionDep,
        session_location : SessionLocation
    ) :
    if client_ip is not None:
        try:
            location = geoip.lookup_ip(geoip.reader, client_ip)
        except Exception:
            location = None
            
        session_location = SessionLocation(
            status=LocationStatus.logged
        )

        if location is not None:
            session_location.country = location.get("country")
            session_location.country_code = location.get("country_code")
            session_location.city = location.get("city")
            session_location.latitude = location.get("latitude")
            session_location.longitude = location.get("longitude")

        print(session_location.status , session_location.country , session_location.city)
        db.add(session_location)
        db.commit()