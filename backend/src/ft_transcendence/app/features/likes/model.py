from datetime import datetime

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now


class PostLike(IdMixin, SQLModel, table=True):
    __tablename__ = "post_likes"

    post_id: int = Field(foreign_key="posts.id", ondelete="CASCADE")
    account_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    created_at: datetime = Field(default_factory=time_now)

    __table_args__ = (
        UniqueConstraint(
            "post_id",
            "account_id",
            name="uq_post_likes_post_id_account_id",
        ),
    )


