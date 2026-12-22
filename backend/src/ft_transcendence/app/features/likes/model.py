from datetime import datetime

from sqlalchemy import DateTime, Index, UniqueConstraint
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now


class PostLike(IdMixin, SQLModel, table=True):
    __tablename__ = "post_likes"

    post_id: int = Field(foreign_key="posts.id", ondelete="CASCADE")
    account_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    created_at: datetime = Field(
        default_factory=time_now,
        sa_type=DateTime(timezone=True),
    )

    __table_args__ = (
        UniqueConstraint(
            "post_id",
            "account_id",
            name="uq_post_likes_post_id_account_id",
        ),
        Index("ix_post_likes_account_post", "account_id", "post_id"),
        Index("ix_post_likes_created_post", "created_at", "post_id"),
    )
