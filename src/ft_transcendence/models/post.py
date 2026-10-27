from ft_transcendence.models.id import IdUuid
from sqlalchemy import Text
from datetime import datetime
from ft_transcendence.utils import time_now
from sqlmodel import SQLModel, Field, text

class Post(IdUuid, SQLModel, table=True):
    __tablename__ = "posts"

    user_id: str = Field(foreign_key="accounts.id", ondelete="CASCADE")
    creation_date:datetime = Field(default_factory=time_now)
    content:str = Field(sa_type=Text, max_length=255)
