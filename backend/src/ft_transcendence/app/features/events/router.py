import asyncio
from collections.abc import AsyncIterator

from fastapi import APIRouter, Cookie, HTTPException, Depends, Header
from sqlmodel import select, or_
from fastapi.responses import StreamingResponse

from ft_transcendence.app.core.database import get_session
from ft_transcendence.app.features.auth.model import AuthSession
from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.core.security import hash_token
from ft_transcendence.app.features.events.hub import hub
from ft_transcendence.app.features.friends.model import Friendship, FriendshipStatus

HEARTBEAT_SECONDS = 15
RECONNECT_DELAY_MS = 3000

events_router = APIRouter(prefix="/events", tags=["events"])

def get_stream_user_id(
        session_token: str | None = Cookie(default=None, alias="session_id")
) -> str:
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
        return str(auth_session.account_id)

def get_friend_ids(user_id: str) -> list[str]:
    me = int(user_id)
    with get_session() as db:
        friendships = db.exec(
            select(Friendship).where(
                Friendship.status == FriendshipStatus.accepted,
                or_(Friendship.requester_id == me, Friendship.addressee_id == me)
            )
        ).all()
        return [
            str(f.addressee_id if f.requester_id == me else f.requester_id)
            for f in friendships
        ]

def publish_presence(user_id: str, online: bool) -> None:
    hub.publish(
        get_friend_ids(user_id),
        "presence",
        {"user_id": int(user_id), "online": online},
        store=False
    )

async def _event_stream(user_id: str, last_event_id: int | None) -> AsyncIterator[str]:
    sub, backlog, is_first = hub.subscribe(user_id, last_event_id)
    try:
        if is_first:
            publish_presence(user_id, True)
        yield f"retry: {RECONNECT_DELAY_MS}\n\n"
        for event in backlog:
            yield event.encode()
        while not sub.overflowed:
            try:
                event = await asyncio.wait_for(sub.queue.get(), HEARTBEAT_SECONDS)
            except TimeoutError:
                yield ":ping\n\n"
                continue
            yield event.encode()
    finally:
        if hub.unsubscribe(sub):
            publish_presence(user_id, False)

def _parse_event_id(value: str | None) -> int | None:
    try:
        return int(value) if value is not None else None
    except ValueError:
        return None

@events_router.get("")
async def stream_events(
    user_id: str = Depends(get_stream_user_id),
    last_event_id: str | None = Header(default=None),
) -> StreamingResponse:
    return StreamingResponse(
        _event_stream(user_id, _parse_event_id(last_event_id)),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
