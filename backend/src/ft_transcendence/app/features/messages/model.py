from datetime import datetime

from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlmodel import Field, Relationship, SQLModel

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.features.messages.schema import MessageBase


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


class MessageAudio(SQLModel, table=True):
    __tablename__ = "message_audio"

    message_id: int = Field(primary_key=True, foreign_key="messages.id", ondelete="CASCADE")
    filename: str


class Message(IdMixin, MessageBase, table=True):
    __tablename__ = "messages"

    conversation_id: int = Field(foreign_key="conversations.id", ondelete="CASCADE")
    sender_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    created_at: datetime = Field(default_factory=time_now)
    audio: MessageAudio | None = Relationship(
        cascade_delete=True, sa_relationship_kwargs={"lazy": "joined"}
    )

    @property
    def audio_url(self) -> str | None:
        return f"/messages/{self.id}/audio" if self.audio else None
