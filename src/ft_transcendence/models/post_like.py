from datetime import datetime

from sqlalchemy import UniqueConstraint
from sqlmodel import SQLModel, Field

from ft_transcendence.models.id import IdUuid
from ft_transcendence.utils import time_now
import uuid

class PostLikeStatus(SQLModel):
    post_id: str
    like_count: int


class PostLike(IdUuid, SQLModel, table=True):
    __tablename__ = "post_likes"

    post_id: uuid.UUID = Field(foreign_key="posts.id", ondelete="CASCADE")
    account_id: uuid.UUID = Field(foreign_key="accounts.id", ondelete="CASCADE")
    created_at: datetime = Field(default_factory=time_now)

    __table_args__ = (
        UniqueConstraint(
            "post_id",
            "account_id",
            name="uq_post_likes_post_id_account_id",
        ),
    )
