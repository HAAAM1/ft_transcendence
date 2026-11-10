from fastapi import APIRouter

from ft_transcendence.models.session import (
    SessionCreate,
    SessionRead,
)


session_router = APIRouter(prefix="/sessions", tags=["sessions"])


@session_router.post("", response_model=SessionRead, status_code=201)
def create_session(credentials: SessionCreate) -> SessionRead:
    """Authenticate an account and create a session."""
    pass


@session_router.get("/current", response_model=SessionRead)
def get_current_session() -> SessionRead:
    """Retrieve the authenticated account's current session."""
    pass


@session_router.delete("/current", status_code=204)
def delete_current_session() -> None:
    """Revoke the authenticated account's current session."""
    pass


@session_router.get("", response_model=list[SessionRead])
def get_sessions() -> list[SessionRead]:
    """List active sessions for the authenticated account."""
    pass


@session_router.delete("/{session_id}", status_code=204)
def delete_session(session_id: str) -> None:
    """Revoke one of the authenticated account's sessions."""
    pass
