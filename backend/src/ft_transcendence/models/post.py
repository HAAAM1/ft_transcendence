from datetime import datetime

from sqlalchemy import Text
from sqlmodel import Field, SQLModel

from ft_transcendence.models.id import IdMixin
from ft_transcendence.types import TrimmedStr
from ft_transcendence.utils import time_now

class PostBase(SQLModel):
    content: TrimmedStr = Field(sa_type=Text, min_length=1, max_length=255)


class PostCreate(PostBase):
    pass


class PostAuthorRead(SQLModel):
    account_id: int
    display_name: str
    avatar_url: str


class PostRead(PostBase):
    id: int
    created_at: datetime
    author: PostAuthorRead
    like_count: int
    comment_count: int
    liked_by_me: bool
    # True when the currently authenticated user has bookmarked this post.
    bookmarked_by_me: bool = False


class PaginatedPosts(SQLModel):
    posts: list[PostRead]
    cursor: str | None


class PostSearchResult(SQLModel):
    posts: list[PostRead]
    total: int
    offset: int
    limit: int


class Post(IdMixin, PostBase, table=True):
    __tablename__ = "posts"

    account_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    created_at: datetime = Field(default_factory=time_now)
