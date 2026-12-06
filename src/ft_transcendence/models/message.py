from datetime import datetime

from pydantic import field_validator
from sqlalchemy import Text
from sqlmodel import SQLModel, Field


from ft_transcendence.models.id import IdMixin
from ft_transcendence.utils import time_now

class MessageBase(SQLModel):
    content: str = Field(sa_type=Text, min_length=1, max_length=255)

    @field_validator("content")
    @classmethod
    def content_must_not_be_blank(cls, content: str) -> str:
        content = content.strip()
        if not content:
            raise ValueError("content must not be blank")
        return content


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
