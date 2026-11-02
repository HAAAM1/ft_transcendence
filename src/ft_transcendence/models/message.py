from ft_transcendence.models.id import IdUuid
from sqlalchemy import Text
from datetime import datetime
from ft_transcendence.utils import time_now
from sqlmodel import SQLModel, Field

class MessageCreate(SQLModel):
    content: str = Field(sa_type=Text, max_length=255)


class DirectMessageCreate(SQLModel):
    recipient_id: str
    content: str = Field(sa_type=Text, max_length=255)


class MessageRead(SQLModel):
    id: str
    conversation_id: str
    sender_id: str
    content: str
    creation_date: datetime


class PaginatedMessages(SQLModel):
    messages: list[MessageRead]
    cursor: str | None


class Message(IdUuid, SQLModel, table=True):
    __tablename__ = "messages"

    conversation_id: str = Field(foreign_key="conversations.id", ondelete="CASCADE")
    sender_id: str = Field(foreign_key="accounts.id")
    creation_date: datetime = Field(default_factory=time_now)
    content: str = Field(sa_type=Text, max_length=255)

