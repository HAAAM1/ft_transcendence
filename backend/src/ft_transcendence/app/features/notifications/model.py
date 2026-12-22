from datetime import datetime

from sqlalchemy import Text
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now


class Notification(IdMixin, SQLModel, table=True):
    __tablename__ = "notifications"

    user_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    actor_id: int | None = Field(default=None, foreign_key="accounts.id", ondelete="CASCADE")
    target_id: int | None = Field(default=None, foreign_key="posts.id", ondelete="CASCADE")
    conversation_id: int | None = Field(default=None, foreign_key="conversations.id", ondelete="CASCADE")
    type: str = Field(max_length=50)
    title: str = Field(max_length=255)
    message: str = Field(sa_type=Text)
    is_read: bool = Field(default=False)
    creation_date: datetime = Field(default_factory=time_now)
