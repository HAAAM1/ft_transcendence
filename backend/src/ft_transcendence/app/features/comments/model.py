from datetime import datetime

from sqlmodel import Field

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.features.comments.schema import CommentBase


class Comment(IdMixin, CommentBase, table=True):
    __tablename__ = "comments"

    user_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    post_id: int = Field(foreign_key="posts.id", ondelete="CASCADE")
    creation_date: datetime = Field(default_factory=time_now)
