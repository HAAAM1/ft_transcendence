from datetime import datetime
from typing import TYPE_CHECKING, Optional, Self

from fastapi import UploadFile
from pydantic import model_validator
from sqlalchemy import Text
from sqlmodel import CheckConstraint, Field, Relationship, SQLModel

from ft_transcendence.models.id import IdMixin
from ft_transcendence.types import TrimmedStr
from ft_transcendence.utils import time_now

if TYPE_CHECKING:
    from ft_transcendence.models.uploadedFile import UploadedFile


class PostBase(SQLModel):
    content: Optional[TrimmedStr] = Field(
        default=None,
        sa_type=Text,
        min_length=1,
        max_length=255,
    )


class PostCreate(PostBase):
    file: Optional[UploadFile] = None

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
    # True when the currently authenticated user has bookmarked this post.
    bookmarked_by_me: bool = False


class PaginatedPosts(SQLModel):
    posts: list[PostRead]
    cursor: str | None


class PostSearchResult(SQLModel):
    posts: list[PostRead]
    next_offset: int | None


# deoesnt have a constraint to force a post to have either content or attachment
class Post(IdMixin, PostBase, table=True):
    __tablename__ = "posts"

   
    account_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    created_at: datetime = Field(default_factory=time_now)
    attachment: Optional["UploadedFile"] = Relationship(
        sa_relationship_kwargs={"lazy": "joined"}
    )

    @property
    def attachment_url(self) -> Optional[str]:
        if self.attachment is None or self.attachment.deleted:
            return None
        return f"/posts/{self.id}/attachement"
