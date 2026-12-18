from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import CheckConstraint
from sqlmodel import Field, Relationship, SQLModel

from ft_transcendence.models.id import IdMixin
from ft_transcendence.utils import time_now

if TYPE_CHECKING:
    from ft_transcendence.models.post import Post
    from ft_transcendence.models.profile import Profile


class UploadedFileBase(IdMixin, SQLModel):
    created_at: datetime = Field(default_factory=time_now)


class UploadedFile(UploadedFileBase, table=True):
    __tablename__ = "uploaded_files"
    __table_args__ = (
        CheckConstraint(
            "profile_id IS NULL OR post_id IS NULL",
            name="ck_uploaded_file_single_parent",
        ),
    )

    path: str = Field(unique=True)
    deleted: bool = Field(default=False)
    profile_id: int | None = Field(default=None, foreign_key="profiles.account_id", unique=True, ondelete="SET NULL")
    post_id: int | None = Field(default=None, foreign_key="posts.id", unique=True, ondelete="SET NULL")

    
