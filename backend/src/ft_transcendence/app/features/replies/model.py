from datetime import datetime

from sqlmodel import Field

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.features.replies.schema import ReplyBase


class Reply(IdMixin, ReplyBase, table=True):
    __tablename__ = "replies"

    user_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    comment_id: int = Field(foreign_key="comments.id", ondelete="CASCADE", index=True)
    creation_date: datetime = Field(default_factory=time_now)
