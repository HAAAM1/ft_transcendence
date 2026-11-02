from sqlalchemy import CheckConstraint
from sqlalchemy import UniqueConstraint
from ft_transcendence.models.id import IdUuid
from sqlalchemy import Text
from datetime import datetime
from ft_transcendence.utils import time_now
from sqlmodel import SQLModel, Field


class ConversationRead(SQLModel):
    id: str
    user1_id: str
    user2_id: str
    creation_date: datetime
    updated_at: datetime


class PaginatedConversations(SQLModel):
    conversations: list[ConversationRead]
    cursor: str | None


class Conversation(IdUuid, SQLModel, table=True):
    __tablename__ = "conversations"

    user1_id: str = Field(foreign_key="accounts.id", ondelete="CASCADE")
    user2_id: str = Field(foreign_key="accounts.id", ondelete="CASCADE")
    creation_date: datetime = Field(default_factory=time_now)
    updated_at: datetime = Field(default_factory=time_now)
    content: str = Field(sa_type=Text, max_length=255)
    __table_args__ = (
        CheckConstraint("user1_id < user2_id", name="check_user_order"),
        UniqueConstraint("user1_id", "user2_id", name="unique_user_pair"),
    )

