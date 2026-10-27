from ft_transcendence.models.id import IdUuid
from sqlalchemy import UniqueConstraint
from sqlalchemy import Text
from datetime import datetime
from ft_transcendence.utils import time_now
from sqlmodel import SQLModel, Field, text

class Post_like(IdUuid, SQLModel, table=True):
    __tablename__ = "post_likes"

    post_id: str = Field(foreign_key="posts.id", ondelete="CASCADE")
    user_id: str = Field(foreign_key="accounts.id", ondelete="CASCADE")
    creation_date:datetime = Field(default_factory=time_now)

    __table_args__ = (
        UniqueConstraint("post_id", "user_id", name="unique_like"),
    )
