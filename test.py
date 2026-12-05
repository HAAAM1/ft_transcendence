from dataclasses import dataclass
from typing import Any
import json

@dataclass(frozen=True, slots=True)
class Event:
    id: int
    type: str
    data: dict[str, Any]

    def encode(self) -> str:
        payload = json.dumps(self.data, default=str)
        return f"id: {self.id}\nenvent: {self.type}\ndata: {payload}\n\n"



event = Event(
    id = 1,
    type = "msg",
    data = {"text": "hello world", "status": 200},
)

print(event.encode())
