from sqlalchemy import Text
from datetime import datetime
from ft_transcendence.utils import time_now
from sqlmodel import SQLModel, Field, text

class Comment(SQLModel, table=True):
    __tablename__ = "comments"

    id: str | None = Field(
        default=None,
        primary_key=True,
        #for sqlit only
        sa_column_kwargs={
            "server_default": text("hex(randomblob(16))")
        }
    )
    user_id: str = Field(foreign_key="accounts.id", ondelete="CASCADE")
    post_id: str = Field(foreign_key="posts.id", ondelete="CASCADE")
    creation_date:datetime = Field(default_factory=time_now)
    content:str = Field(sa_type=Text, max_length=255)
