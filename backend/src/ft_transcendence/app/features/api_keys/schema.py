from datetime import datetime
from typing import Annotated

from pydantic import Field
from sqlmodel import SQLModel

from ft_transcendence.app.common.types import TrimmedStr


class APIKeyCreate(SQLModel):
    name: Annotated[TrimmedStr, Field(min_length=1, max_length=50)]


class APIKeyRead(SQLModel):
    id: int
    name: str
    created_at: datetime


class APIKeyCreated(APIKeyRead):
    api_key: str
