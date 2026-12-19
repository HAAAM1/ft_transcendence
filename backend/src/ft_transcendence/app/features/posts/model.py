from datetime import datetime

from sqlmodel import Field

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.features.posts.schema import PostBase


class Post(IdMixin, PostBase, table=True):
    __tablename__ = "posts"

    account_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    created_at: datetime = Field(default_factory=time_now)
