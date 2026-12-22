from datetime import datetime

from sqlalchemy import DateTime, Index
from sqlmodel import Field, Relationship

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.features.posts.schema import PostBase
from ft_transcendence.app.features.societies.model import Society
from ft_transcendence.app.features.uploads.model import UploadedFile


class Post(IdMixin, PostBase, table=True):
    __tablename__ = "posts"
    __table_args__ = (
        Index(
            "ix_posts_account_feed",
            "account_id",
            "society_id",
            "parent_id",
            "created_at",
            "id",
        ),
        Index(
            "ix_posts_society_feed",
            "society_id",
            "parent_id",
            "created_at",
            "id",
        ),
        Index(
            "ix_posts_parent_created",
            "parent_id",
            "created_at",
            "id",
        ),
    )

    account_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    society_id: int | None = Field(
        default=None,
        foreign_key="societies.id",
        ondelete="CASCADE",
        index=True,
    )
    parent_id: int | None = Field(
        default=None,
        foreign_key="posts.id",
        ondelete="CASCADE",
        index=True,
    )
    created_at: datetime = Field(
        default_factory=time_now,
        index=True,
        sa_type=DateTime(timezone=True),
    )
    attachment: UploadedFile | None = Relationship(
        sa_relationship_kwargs={"lazy": "joined"}
    )
    society: Society | None = Relationship(
        sa_relationship_kwargs={"lazy": "joined"}
    )

    @property
    def attachment_url(self) -> str | None:
        if self.attachment is None or self.attachment.deleted:
            return None
        return f"/posts/{self.id}/attachement"

    @property
    def society_name(self) -> str | None:
        if self.society is None:
            return None
        return self.society.name
