from datetime import datetime
from typing import Self

from fastapi import UploadFile
from pydantic import field_validator, model_validator
from sqlalchemy import Text
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.types import TrimmedStr


class PostBase(SQLModel):
    content: TrimmedStr | None = Field(
        default=None,
        sa_type=Text,
        min_length=1,
        max_length=255,
    )


class PostCreate(PostBase):
    file: UploadFile | None = None

    @field_validator("content", mode="before")
    @classmethod
    def normalize_line_breaks(cls, value: object) -> object:
        # Browsers encode textarea line breaks as CRLF in multipart requests.
        if isinstance(value, str):
            return value.replace("\r\n", "\n").replace("\r", "\n").strip() or None
        return value

    @model_validator(mode="after")
    def require_content_or_file(self) -> Self:
        if self.content is None and self.file is None:
            raise ValueError("A post must contain text or a file.")
        return self


class PostAuthorRead(SQLModel):
    account_id: int
    display_name: str
    avatar_url: str | None


class PostRead(PostBase):
    id: int
    created_at: datetime
    author: PostAuthorRead
    like_count: int
    comment_count: int
    liked_by_me: bool
    attachment_url: str | None
    bookmarked_by_me: bool = False
    society_id: int | None = None
    society_name: str | None = None
    parent_id: int | None = None


class PaginatedPosts(SQLModel):
    posts: list[PostRead]
    cursor: str | None
