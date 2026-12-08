from datetime import datetime

from sqlalchemy import Text
from sqlmodel import SQLModel, Field


from ft_transcendence.models.id import IdMixin
from ft_transcendence.types import TrimmedStr
from ft_transcendence.utils import time_now

class MessageBase(SQLModel):
    content: TrimmedStr = Field(sa_type=Text, min_length=1, max_length=255)


class MessageCreate(MessageBase):
    recipient_id: int


class MessageRead(MessageBase):
    id: int
    conversation_id: int
    sender_id: int
    created_at: datetime


class PaginatedMessages(SQLModel):
    messages: list[MessageRead]
    next_cursor: str | None


class Message(IdMixin, MessageBase, table=True):
    __tablename__ = "messages"

    conversation_id: int = Field(foreign_key="conversations.id", ondelete="CASCADE")
    sender_id: int = Field(foreign_key="accounts.id")
    created_at: datetime = Field(default_factory=time_now)
