from dataclasses import dataclass
from typing import Any
import json

import asyncio

import threading
import itertools
import time
from collections import defaultdict, deque

QUEUE_SIZE = 256
HISTORY_PER_USER = 100

@dataclass(frozen=True, slots=True)
class Event:
    id: int
    type: str
    data: dict[str, Any]

    def encode(self) -> str:
        payload = json.dumps(self.data, default=str)
        return f"id: {self.id}\nevent: {self.type}\ndata: {payload}\n\n"


class Subscription:
    __slots__ = ("user_id", "queue", "overflowed")
    def __init__(self, user_id: str) -> None:
        self.user_id = user_id
        self.queue: asyncio.Queue[Event] = asyncio.Queue(maxsize=QUEUE_SIZE)
        self.overflowed = False

class EventHub:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._loop: asyncio.AbstractEventLoop | None = None
        self.ids = itertools.count(time.time_ns() // 1000)
        self._subs: dict[str, set[Subscription]] = defaultdict(set)
        self._history: dict[str, deque[Event]] = defaultdict(
            lambda: deque(maxlen=HISTORY_PER_USER)
        )
        self._broadcast_history: deque[Event] = deque(
            maxlen=HISTORY_PER_USER
        )
    def bind_loop(self, loop: asyncio.AbstractEventLoop) -> None:
        self._loop = loop

    def subscribe(self, user_id: str, last_event_id: int | None = None
        ) ->tuple[Subscription, list[Event]]:
        sub = Subscription(user_id)
        with self._lock:
            self._subs[user_id].add(sub)
            backlog = self._missed_events(user_id, last_event_id)
        return sub, backlog

    def _missed_events(self, user_id: str, last_event_id: int | None) -> list[Event]:
        if last_event_id is None:
            return []
        events = [
            event
            for event in (
                *self._history.get(user_id, ()),
                *self._broadcast_history,
            )
            if event.id > last_event_id
        ]
        events.sort(key=lambda event: event.id)
        return events

    def unsubscribe(self, sub: Subscription) -> None:
        with self._lock:
            subs = self._subs.get(sub.user_id)
            if subs is None:
                return
            subs.discard(sub)
            if not subs:
                del self._subs[sub.user_id]

    def is_online(self, user_id: str) -> bool:
        with self._lock:
            return bool(self._subs.get(user_id))
