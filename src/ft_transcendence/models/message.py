from ft_transcendence.models.id import IdUuid
from sqlalchemy import Text
from datetime import datetime
from ft_transcendence.utils import time_now
from sqlmodel import SQLModel, Field

class Message(IdUuid, SQLModel, table=True):
    __tablename__ = "messages"

    conversation_id: str = Field(foreign_key="conversations.id", ondelete="CASCADE")
    sender_id: str = Field(foreign_key="accounts.id")
    creation_date:datetime = Field(default_factory=time_now)
    content:str = Field(sa_type=Text, max_length=255)
