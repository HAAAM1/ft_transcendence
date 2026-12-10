from fastapi import APIRouter
from fastapi import Cookie, HTTPException
from sqlmodel import select

from ft_transcendence.database import get_session
from ft_transcendence.models.session import AuthSession
from ft_transcendence.utils import time_now
from ft_transcendence.utils.security import hash_session_token


events_router = APIRouter(prefix="/events", tags=["events"])

def get_stream_user_id(
        session_token: str | None = Cookie(default=None, alias="session_id")
) -> str:
    if session_token is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    with get_session() as db:
        auth_session = db.exec(
            select(AuthSession).where(
                AuthSession.token_hash == hash_session_token(session_token)
            )
        ).first()
        if auth_session is None:
            raise HTTPException(status_code=401, detail="Invalid session")
        if auth_session.expires_at <= time_now():
            raise HTTPException(status_code=401, detail="Session expired")
        return auth_session.account_id
