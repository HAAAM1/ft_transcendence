from datetime import datetime

from sqlalchemy import Text
from sqlmodel import Field, SQLModel

from ft_transcendence.models.id import IdMixin
from ft_transcendence.types import TrimmedStr
from ft_transcendence.utils import time_now

class CommentBase(SQLModel):
    content: TrimmedStr = Field(sa_type=Text, min_length=1, max_length=255)


class CommentCreate(CommentBase):
    pass


class CommentAuthorRead(SQLModel):
    account_id: int
    display_name: str
    avatar_url: str


class CommentRead(CommentBase):
    id: int
    post_id: int
    creation_date: datetime
    author: CommentAuthorRead
    # Number of replies in the `replies` table pointing to this comment.
    reply_count: int = 0


class PaginatedComments(SQLModel):
    comments: list[CommentRead]
    cursor: str | None


class Comment(IdMixin, CommentBase, table=True):
    __tablename__ = "comments"

    user_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    post_id: int = Field(foreign_key="posts.id", ondelete="CASCADE")
    creation_date: datetime = Field(default_factory=time_now)
