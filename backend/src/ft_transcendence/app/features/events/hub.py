from dataclasses import dataclass
from typing import Any
import json

import asyncio

import threading
import itertools
import time
from collections import defaultdict, deque
from collections.abc import Iterable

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

def _check_event_type(event_type: str) -> None:
    if not event_type or "\n" in event_type or "\r" in event_type:
        raise ValueError("event type must be a non-empty single line")

class EventHub:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._loop: asyncio.AbstractEventLoop | None = None
        self._ids = itertools.count(time.time_ns() // 1000)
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
            is_first = not self._subs.get(user_id)
            self._subs[user_id].add(sub)
            backlog = self._missed_events(user_id, last_event_id)
        return sub, backlog, is_first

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

    def unsubscribe(self, sub: Subscription) -> bool:
        with self._lock:
            subs = self._subs.get(sub.user_id)
            if subs is None or sub not in subs:
                return False
            subs.discard(sub)
            if subs:
                return False
            del self._subs[sub.user_id]
            return True

    def is_online(self, user_id: str) -> bool:
        with self._lock:
            return bool(self._subs.get(user_id))

    def publish(self, user_ids: Iterable[str], event_type: str,
                data: dict[str, Any], store: bool = True) -> None:
        _check_event_type(event_type)
        with self._lock:
            event = Event(next(self._ids), event_type, data)
            targets: list[Subscription] = []
            for user_id in set(user_ids):
                if store:
                    self._history[user_id].append(event)
                targets.extend(self._subs.get(user_id, ()))
            self._schedule(event, targets)

    def broadcast(self, event_type: str, data: dict[str, Any]) -> None:
        _check_event_type(event_type)
        with self._lock:
            event = Event(next(self._ids), event_type, data)
            self._broadcast_history.append(event)
            targets = [sub for subs in self._subs.values() for sub in subs]
            self._schedule(event, targets)

    def _schedule(self, event: Event, targets: list[Subscription]) -> None:
        if not targets or self._loop is None:
            return
        try:
            self._loop.call_soon_threadsafe(self._deliver, event, targets)
        except RuntimeError:
            pass

    @staticmethod
    def _deliver(event: Event, targets: list[Subscription]) -> None:
        for sub in targets:
            try:
                sub.queue.put_nowait(event)
            except asyncio.QueueFull:
                sub.overflowed = True

hub = EventHub()