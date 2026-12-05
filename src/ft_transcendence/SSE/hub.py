from dataclasses import dataclass
from typing import Any
import json

import asyncio

QUEUE_SIZE = 256

@dataclass(frozen=True, slots=True)
class Event:
    id: int
    type: str
    data: dict[str, Any]

    def encode(self) -> str:
        payload = json.dumps(self.data, default=str)
        return f"id: {self.id}\nenvent: {self.type}\ndata: {payload}\n\n"


class Subscription:
    __slots__ = ("user_id", "queue", "overflowed")
    def __init__(self, user_id: str) -> None:
        self.user_id = user_id
        self.queue: asyncio.Queue[Event] = asyncio.Queue(maxsize=QUEUE_SIZE)
        self.overflowed = False
