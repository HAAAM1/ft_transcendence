from datetime import datetime
from typing import Optional, Self

from fastapi import UploadFile
from pydantic import model_validator
from sqlalchemy import Text
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.types import TrimmedStr


class PostBase(SQLModel):
    content: Optional[TrimmedStr] = Field(
        default=None,
        sa_type=Text,
        min_length=1,
        max_length=255,
    )


class PostCreate(PostBase):
    file: Optional[UploadFile] = None
    parent_id: Optional[int] = None

    @model_validator(mode="after")
    def require_content_or_file(self) -> Self:
        if self.content is None and self.file is None:
            raise ValueError("A post must contain text or a file.")
        return self


class PostAuthorRead(SQLModel):
    account_id: int
    display_name: str
    avatar_url: Optional[str]


class PostRead(PostBase):
    id: int
    created_at: datetime
    author: PostAuthorRead
    like_count: int
    comment_count: int
    liked_by_me: bool
    attachment_url: Optional[str]
    bookmarked_by_me: bool = False
    society_id: Optional[int] = None
    parent_id: Optional[int] = None
    depth: int = 0


class PaginatedPosts(SQLModel):
    posts: list[PostRead]
    cursor: str | None


class PostSearchResult(SQLModel):
    posts: list[PostRead]
    next_offset: int | None
