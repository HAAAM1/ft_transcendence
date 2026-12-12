from datetime import datetime

from pydantic import field_validator
from sqlalchemy import Text
from sqlmodel import Field, SQLModel

from ft_transcendence.models.id import IdUuid
from ft_transcendence.utils import time_now
import uuid

class PostBase(SQLModel):
    content: str = Field(sa_type=Text, min_length=1, max_length=255)

    @field_validator("content")
    @classmethod
    def content_must_not_be_blank(cls, content: str) -> str:
        content = content.strip()
        if not content:
            raise ValueError("content must not be blank")
        return content


class PostCreate(PostBase):
    pass


class PostAuthorRead(SQLModel):
    account_id: str
    display_name: str
    avatar_url: str


class PostRead(PostBase):
    id: str
    created_at: datetime
    author: PostAuthorRead
    like_count: int
    comment_count: int
    liked_by_me: bool


class PaginatedPosts(SQLModel):
    posts: list[PostRead]
    cursor: str | None


class PostSearchResult(SQLModel):
    posts: list[PostRead]
    total: int
    offset: int
    limit: int


class Post(IdUuid, PostBase, table=True):
    __tablename__ = "posts"

    account_id: uuid.UUID = Field(foreign_key="accounts.id", ondelete="CASCADE")
    created_at: datetime = Field(default_factory=time_now)
