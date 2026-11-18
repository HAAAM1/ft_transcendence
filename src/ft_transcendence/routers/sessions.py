from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlmodel import Session, select

from ft_transcendence.config import get_settings
from ft_transcendence.database import get_db
from ft_transcendence.models.account import Account
from ft_transcendence.models.session import AuthSession, SessionCreate, SessionRead
from ft_transcendence.utils import time_now
from ft_transcendence.utils.security import create_session, verify_password
from ft_transcendence.utils.security import (
    get_current_session as get_authenticated_session,
)

session_router = APIRouter(prefix="/sessions", tags=["sessions"])


@session_router.post("", response_model=SessionRead, status_code=201)
def create_session_route(
    credentials: SessionCreate,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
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

    response.set_cookie(
        key="session_id",
        value=token,
        httponly=True,
        # secure=True, this for https request
        samesite="lax",
        max_age=get_settings().auth_session_expire_minutes * 60,
    )
    return auth_session


@session_router.get("/current", response_model=SessionRead)
def get_current_session(
    auth_session: AuthSession = Depends(get_authenticated_session),
) -> AuthSession:
    return auth_session


@session_router.delete("/current", status_code=204)
def delete_current_session(
    response: Response,
    auth_session: AuthSession = Depends(get_authenticated_session),
    db: Session = Depends(get_db),
) -> None:
    db.delete(auth_session)
    db.commit()
    response.delete_cookie(
        key="session_id",
        httponly=True,
        # secure=True, this for https request
         samesite="lax",
    )


@session_router.get("", response_model=list[SessionRead])
def get_sessions(
    auth_session: AuthSession = Depends(get_authenticated_session),
    db: Session = Depends(get_db),
) -> list[AuthSession]:
    statement = select(AuthSession).where(
        AuthSession.account_id == auth_session.account_id,
        AuthSession.expires_at > time_now(),
    )
    sessions = db.exec(statement).all()
    return sessions


@session_router.delete("/{session_id}", status_code=204)
def delete_session(
    session_id: str,
    auth_session: AuthSession = Depends(get_authenticated_session),
    db: Session = Depends(get_db),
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
