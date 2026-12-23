from datetime import datetime

from sqlalchemy import Text
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.types import TrimmedStr
from ft_transcendence.app.features.profiles.schema import ProfileRead


class ConversationRead(SQLModel):
    id: int
    profile: ProfileRead
    user1_id: int
    user2_id: int
    creation_date: datetime
    updated_at: datetime


class PaginatedConversations(SQLModel):
    conversations: list[ConversationRead]
    cursor: str | None


class MessageBase(SQLModel):
    content: str = Field(sa_type=Text, min_length=1)


class MessageCreate(MessageBase):
    content: TrimmedStr = Field(min_length=1)
    recipient_id: int


class MessageRead(MessageBase):
    id: int
    conversation_id: int
    sender_id: int
    created_at: datetime


class PaginatedMessages(SQLModel):
    messages: list[MessageRead]
    next_cursor: str | None
