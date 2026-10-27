from sqlalchemy import UniqueConstraint
from sqlalchemy import Text
from datetime import datetime
from ft_transcendence.utils import time_now
from sqlmodel import SQLModel, Field, text

class Post_like(SQLModel, table=True):
    __tablename__ = "post_likes"

    id: str | None = Field(
        default=None,
        primary_key=True,
        #for sqlit only
        sa_column_kwargs={
            "server_default": text("hex(randomblob(16))")
        }
    )
    post_id: str = Field(foreign_key="posts.id", ondelete="CASCADE")
    user_id: str = Field(foreign_key="accounts.id", ondelete="CASCADE")
    creation_date:datetime = Field(default_factory=time_now)

    __table_args__ = (
        UniqueConstraint("post_id", "user_id", name="unique_like"),
    )
