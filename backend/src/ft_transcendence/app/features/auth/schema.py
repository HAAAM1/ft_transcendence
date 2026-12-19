from datetime import datetime

from pydantic import EmailStr
from sqlmodel import Field, SQLModel


class SessionCreate(SQLModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class SessionRead(SQLModel):
    id: int
    ip_address: str | None
    user_agent: str | None
    created_at: datetime
    expires_at: datetime


class PaginatedSessionRead(SQLModel):
    next_cursor: str | None = None
    sessions: list[SessionRead]
