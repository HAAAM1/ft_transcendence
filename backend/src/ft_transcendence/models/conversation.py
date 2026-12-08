from sqlalchemy import CheckConstraint
from sqlalchemy import UniqueConstraint
from ft_transcendence.models.id import IdMixin
from datetime import datetime
from ft_transcendence.utils import time_now
from sqlmodel import SQLModel, Field

class ConversationRead(SQLModel):
    id: int
    user1_id: int
    user2_id: int
    creation_date: datetime
    updated_at: datetime


class PaginatedConversations(SQLModel):
    conversations: list[ConversationRead]
    cursor: str | None


class Conversation(IdMixin, SQLModel, table=True):
    __tablename__ = "conversations"

    user1_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    user2_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    creation_date: datetime = Field(default_factory=time_now)
    updated_at: datetime = Field(default_factory=time_now)
    __table_args__ = (
        CheckConstraint("user1_id < user2_id", name="check_user_order"),
        UniqueConstraint("user1_id", "user2_id", name="unique_user_pair"),
    )
