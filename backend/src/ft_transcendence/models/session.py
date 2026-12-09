from datetime import datetime
from sqlalchemy import DateTime

from pydantic import EmailStr
from sqlmodel import Field, SQLModel

from ft_transcendence.models.id import IdMixin
from ft_transcendence.utils import time_now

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
    next_cursor : str | None = None
    sessions : list[SessionRead]

class AuthSession(IdMixin, SQLModel, table=True):
    __tablename__ = "sessions"

    account_id: int = Field(
        foreign_key="accounts.id",
        ondelete="CASCADE",
        index=True,
    )
    token_hash: str = Field(max_length=128, unique=True, index=True)
    ip_address: str | None = Field(default=None, max_length=45)
    user_agent: str | None = Field(default=None, max_length=512)
    created_at: datetime = Field(
    default_factory=time_now,
    sa_type=DateTime(timezone=True),
    )
    expires_at: datetime = Field(
    index=True,
    sa_type=DateTime(timezone=True),
    )
