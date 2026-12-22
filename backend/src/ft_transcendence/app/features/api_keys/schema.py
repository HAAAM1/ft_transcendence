from datetime import datetime
from typing import Annotated

from pydantic import Field
from sqlmodel import SQLModel

from ft_transcendence.app.common.types import TrimmedStr

class APIKeyCreate(SQLModel):
    name: Annotated[TrimmedStr, Field(min_length=1, max_length=50)]


class APIKeyCreated(SQLModel):
    id: int
    name: str
    api_key: str
    created_at: datetime


class APIKeyRead(SQLModel):
    id: int
    name: str
    created_at: datetime
