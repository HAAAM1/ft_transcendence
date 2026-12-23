import asyncio
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import StreamingResponse
from sqlmodel import select

from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.core.database import get_session
from ft_transcendence.app.core.dependencies import SessionTokenCookie
from ft_transcendence.app.core.security import hash_token
from ft_transcendence.app.features.auth.model import AuthSession
from ft_transcendence.app.features.events.hub import hub
from ft_transcendence.app.features.feed.repository import get_accepted_friend_ids

HEARTBEAT_SECONDS = 15
RECONNECT_DELAY_MS = 3000

events_router = APIRouter(prefix="/events", tags=["events"])


def get_stream_session(
    session_token: SessionTokenCookie = None,
) -> AuthSession:
    if session_token is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    with get_session() as db:
        auth_session = db.exec(
            select(AuthSession).where(
                AuthSession.token_hash == hash_token(session_token)
            )
        ).first()
        if auth_session is None:
            raise HTTPException(status_code=401, detail="Invalid session")
        if auth_session.expires_at <= time_now():
            raise HTTPException(status_code=401, detail="Session expired")
        return auth_session


def session_active(session_id: int) -> bool:
    with get_session() as db:
        session = db.get(AuthSession, session_id)
        return session is not None and session.expires_at > time_now()


async def _event_stream(
    session: AuthSession, friend_ids: set[str], last_event_id: int | None
) -> AsyncIterator[str]:
    sub, backlog = hub.subscribe(str(session.account_id), last_event_id, friend_ids=friend_ids)
    try:
        yield f"retry: {RECONNECT_DELAY_MS}\n\n"
        for event in backlog:
            yield event.encode()
        loop = asyncio.get_running_loop()
        next_check = loop.time() + HEARTBEAT_SECONDS
        while not sub.overflowed:
            if loop.time() >= next_check:
                # Logout in another tab also closes this session's stream.
                if not await asyncio.to_thread(session_active, session.id):
                    return
                next_check = loop.time() + HEARTBEAT_SECONDS
            try:
                event = await asyncio.wait_for(sub.queue.get(), next_check - loop.time())
            except TimeoutError:
                yield ":ping\n\n"
                continue
            yield event.encode()
    finally:
        hub.unsubscribe(sub)

def _parse_event_id(value: str | None) -> int | None:
    try:
        return int(value) if value is not None else None
    except ValueError:
        return None

@events_router.get("")
def stream_events(
    session: Annotated[AuthSession, Depends(get_stream_session)],
    last_event_id: str | None = Header(default=None),
) -> StreamingResponse:
    with get_session() as db:
        friend_ids = {str(friend_id) for friend_id in get_accepted_friend_ids(db, session.account_id)}
    return StreamingResponse(
        _event_stream(session, friend_ids, _parse_event_id(last_event_id)),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
