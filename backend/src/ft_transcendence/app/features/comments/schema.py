from datetime import datetime

from sqlalchemy import Text
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.types import TrimmedStr


class CommentBase(SQLModel):
    content: TrimmedStr = Field(sa_type=Text, min_length=1, max_length=255)


class CommentCreate(CommentBase):
    pass


class CommentAuthorRead(SQLModel):
    account_id: int
    display_name: str
    avatar_url: str | None = None


class CommentRead(CommentBase):
    id: int
    post_id: int
    creation_date: datetime
    author: CommentAuthorRead
    reply_count: int = 0


class PaginatedComments(SQLModel):
    comments: list[CommentRead]
    cursor: str | None


