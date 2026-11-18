from fastapi import APIRouter, Depends, Request, Response
from sqlmodel import Session, select

from ft_transcendence.database import get_db
from ft_transcendence.models.account import Account
from ft_transcendence.models.session import SessionCreate, SessionRead
from ft_transcendence.utils.security import (
    create_session,
)

session_router = APIRouter(prefix="/sessions", tags=["sessions"])


@session_router.post("", response_model=SessionRead, status_code=201)
def create_session(
    credentials: SessionCreate,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> SessionRead:
    statement = select(Account).where(Account.email == credentials.email)
    account = db.exec(statement).first()


@session_router.get("/current", response_model=SessionRead)
def get_current_session() -> SessionRead:
    """Retrieve the authenticated account's current session."""


@session_router.delete("/current", status_code=204)
def delete_current_session() -> None:
    """Revoke the authenticated account's current session."""


@session_router.get("", response_model=list[SessionRead])
def get_sessions() -> list[SessionRead]:
    """List active sessions for the authenticated account."""


@session_router.delete("/{session_id}", status_code=204)
def delete_session(session_id: str) -> None:
    """Revoke one of the authenticated account's sessions."""
