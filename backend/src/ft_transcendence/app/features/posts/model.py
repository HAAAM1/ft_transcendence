from datetime import datetime
from typing import Optional

from sqlmodel import Field, Relationship

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.features.posts.schema import PostBase
from ft_transcendence.app.features.uploads.model import UploadedFile


class Post(IdMixin, PostBase, table=True):
    __tablename__ = "posts"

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
    created_at: datetime = Field(default_factory=time_now)
    attachment: Optional["UploadedFile"] = Relationship(
        sa_relationship_kwargs={"lazy": "joined"}
    )

    @property
    def attachment_url(self) -> Optional[str]:
        if self.attachment is None or self.attachment.deleted:
            return None
        return f"/posts/{self.id}/attachement"
