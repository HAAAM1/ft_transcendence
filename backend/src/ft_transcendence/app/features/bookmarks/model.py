from datetime import datetime

from sqlalchemy import DateTime, Index, UniqueConstraint
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now


class Bookmark(IdMixin, SQLModel, table=True):
    __tablename__ = "bookmarks"

    post_id: int = Field(foreign_key="posts.id", ondelete="CASCADE", index=True)
    account_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE", index=True)
    created_at: datetime = Field(
        default_factory=time_now,
        sa_type=DateTime(timezone=True),
    )

    __table_args__ = (
        UniqueConstraint(
            "post_id",
            "account_id",
            name="uq_bookmarks_post_id_account_id",
        ),
        Index("ix_bookmarks_account_created", "account_id", "created_at", "id"),
        Index("ix_bookmarks_created_post", "created_at", "post_id"),
    )
