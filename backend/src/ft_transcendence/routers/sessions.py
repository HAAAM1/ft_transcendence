from fastapi import APIRouter, HTTPException, Request, Response, Query
from sqlmodel import select , and_ , or_

from typing import Annotated
from ft_transcendence.config import get_settings
from ft_transcendence.dependencies import (
    AuthenticatedSessionDep,
    SessionDep,
    set_location
)

from ft_transcendence.models.account import Account 
from ft_transcendence.routers.accounts import decode_cursor, encode_cursor
from ft_transcendence.models.session import AuthSession, SessionCreate, SessionRead , PaginatedSessionRead
from ft_transcendence.models.session_location import SessionLocation , LocationStatus
from ft_transcendence.utils import time_now
from ft_transcendence.utils.security import create_session, verify_password

session_router = APIRouter(prefix="/sessions", tags=["sessions"])


@session_router.post("", response_model=SessionRead, status_code=201)
def create_session_route(
    credentials: SessionCreate,
    request: Request,
    response: Response,
    db: SessionDep,
) -> SessionRead:

    statement = select(Account).where(Account.email == credentials.email)
    account = db.exec(statement).first()

    if account is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    if not verify_password(credentials.password, account.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    auth_session, token = create_session(
        account_id=account.id,
        db=db,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )


    client_ip = request.client.host if request.client else None
    session_location = SessionLocation(
                status=LocationStatus.logged
            )
    set_location(client_ip, db , session_location)
    # if client_ip is not None:
    #     try:
    #         location = geoip.lookup_ip(geoip.reader, client_ip)
    #     except Exception:
    #         location = None
            
    #     session_location = SessionLocation(
    #         status=LocationStatus.logged
    #     )

    #     if location is not None:
    #         session_location.country = location.get("country")
    #         session_location.country_code = location.get("country_code")
    #         session_location.city = location.get("city")
    #         session_location.latitude = location.get("latitude")
    #         session_location.longitude = location.get("longitude")

    #     db.add(session_location)
    #     db.commit()

    response.set_cookie(
        key=get_settings().session_cookie_name,
        value=token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=get_settings().auth_session_expire_minutes * 60,
    )
    return auth_session


@session_router.get("/current", response_model=SessionRead)
def get_current_session(
    auth_session: AuthenticatedSessionDep,
) -> AuthSession:
    return auth_session


@session_router.delete("/current", status_code=204)
def delete_current_session(
    response: Response,
    auth_session: AuthenticatedSessionDep,
    db: SessionDep,
) -> None:
    db.delete(auth_session)
    db.commit()
    response.delete_cookie(
        key="session_id",
        httponly=True,
        secure=False,
        samesite="lax",
    )


@session_router.get("", response_model=PaginatedSessionRead)
def get_sessions(
    auth_session: AuthenticatedSessionDep,
    db: SessionDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    cursor: str | None = None
) -> PaginatedSessionRead:

    statement = select(AuthSession).where(
            AuthSession.account_id == auth_session.account_id,
            AuthSession.expires_at > time_now(),
    )

    if cursor:
        cursor_created_at, cursor_session_id = decode_cursor(cursor)
        statement = statement.where(
            or_(
               AuthSession.created_at < cursor_created_at,
               and_(
                   AuthSession.created_at == cursor_created_at,
                   AuthSession.id < cursor_session_id
               )
            )
        )

    statement = statement.order_by(
        AuthSession.created_at.desc(),
        AuthSession.id.desc()
    )
    
    statement = statement.limit(limit + 1)
    sessions = db.exec(statement).all()
    has_next = len(sessions) > limit
    sessions = sessions[:limit]
    next_cursor = None

    if has_next:
        last_session = sessions[-1]

        next_cursor = encode_cursor(
            last_session.created_at,
            last_session.id
        )

    return PaginatedSessionRead(
        sessions=sessions,
        next_cursor=next_cursor
    )


@session_router.delete("/{session_id}", status_code=204)
def delete_session(
    session_id: int,
    auth_session: AuthenticatedSessionDep,
    db: SessionDep,
) -> None:

    statement = select(AuthSession).where(
        AuthSession.id == session_id,
        AuthSession.account_id == auth_session.account_id,
    )
    session_to_delete = db.exec(statement).first()
    if session_to_delete is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found",
        )
    db.delete(session_to_delete)
    db.commit()
