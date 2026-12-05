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

async def test_subscription():
    sub = Subscription("user123")

    # Test attributes
    assert sub.user_id == "user123"
    assert isinstance(sub.queue, asyncio.Queue)
    assert sub.queue.maxsize == 256
    assert sub.overflowed is False

    print("All tests passed!")

asyncio.run(test_subscription())

async def test_subscription():
    sub = Subscription("user123")

    event = Event(
        id=1,
        type="message",
        data={"text": "Hello"}
    )

    await sub.queue.put(event)

    received = await sub.queue.get()

    assert received == event

    print("All tests passed!")