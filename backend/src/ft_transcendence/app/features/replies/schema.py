from datetime import datetime

from sqlalchemy import Text
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.types import TrimmedStr


class ReplyBase(SQLModel):
    content: TrimmedStr = Field(sa_type=Text, min_length=1, max_length=255)


class ReplyCreate(ReplyBase):
    pass


class ReplyAuthorRead(SQLModel):
    account_id: int
    display_name: str
    avatar_url: str | None = None


class ReplyRead(ReplyBase):
    id: int
    comment_id: int
    creation_date: datetime
    author: ReplyAuthorRead


class PaginatedReplies(SQLModel):
    replies: list[ReplyRead]
    cursor: str | None
