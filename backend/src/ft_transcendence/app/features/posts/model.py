from datetime import datetime
from enum import IntEnum
from typing import Optional

from sqlalchemy import CheckConstraint
from sqlmodel import Field, Relationship

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.features.posts.schema import PostBase
from ft_transcendence.app.features.uploads.model import UploadedFile


class PostDepth(IntEnum):
    POST = 0
    COMMENT = 1
    REPLY = 2


class Post(IdMixin, PostBase, table=True):
    __tablename__ = "posts"
    __table_args__ = (
        CheckConstraint(
            "(depth = 0 AND parent_id IS NULL) OR (depth > 0 AND parent_id IS NOT NULL)",
            name="ck_posts_depth_parent_consistency",
        ),
        CheckConstraint(
            "depth >= 0 AND depth <= 2",
            name="ck_posts_depth_range",
        ),
        CheckConstraint(
            "id <> parent_id",
            name="ck_posts_no_self_parent",
        ),
    )

    account_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    society_id: Optional[int] = Field(
        default=None,
        foreign_key="societies.id",
        ondelete="CASCADE",
        index=True,
    )
    parent_id: Optional[int] = Field(
        default=None,
        foreign_key="posts.id",
        ondelete="CASCADE",
        index=True,
    )
    depth: int = Field(default=PostDepth.POST, index=True)
    created_at: datetime = Field(default_factory=time_now)
    attachment: Optional["UploadedFile"] = Relationship(
        sa_relationship_kwargs={"lazy": "joined"}
    )

    @property
    def attachment_url(self) -> Optional[str]:
        if self.attachment is None or self.attachment.deleted:
            return None
        return f"/posts/{self.id}/attachement"
