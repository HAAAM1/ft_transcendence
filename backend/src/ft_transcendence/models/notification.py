from ft_transcendence.models.id import IdMixin
from sqlalchemy import Text
from datetime import datetime
from ft_transcendence.utils import time_now
from sqlmodel import SQLModel, Field, text

class Notification(IdMixin, SQLModel, table=True):
    __tablename__ = "notifications"

    user_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    type: str = Field(max_length=50)
    title: str = Field(max_length=255)
    message:str = Field(sa_type=Text)
    is_read:bool = Field(default=False)
    creation_date:datetime = Field(default_factory=time_now)
