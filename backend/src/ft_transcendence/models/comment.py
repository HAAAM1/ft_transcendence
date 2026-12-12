from datetime import datetime

from sqlalchemy import Text
from sqlmodel import Field, SQLModel

from ft_transcendence.models.id import IdUuid
from ft_transcendence.utils import time_now
import uuid

class CommentBase(SQLModel):
    content: str = Field(sa_type=Text, max_length=255)


class CommentCreate(CommentBase):
    pass


class CommentAuthorRead(SQLModel):
    account_id: str
    display_name: str
    avatar_url: str


class CommentRead(CommentBase):
    id: str
    post_id: str
    creation_date: datetime
    author: CommentAuthorRead


class PaginatedComments(SQLModel):
    comments: list[CommentRead]
    cursor: str | None


class Comment(IdUuid, CommentBase, table=True):
    __tablename__ = "comments"

    user_id: uuid.UUID = Field(foreign_key="accounts.id", ondelete="CASCADE")
    post_id: uuid.UUID = Field(foreign_key="posts.id", ondelete="CASCADE")
    creation_date: datetime = Field(default_factory=time_now)
