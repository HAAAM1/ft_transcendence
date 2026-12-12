from datetime import datetime

from sqlalchemy import Text
from sqlmodel import Field, SQLModel

from ft_transcendence.models.id import IdMixin
from ft_transcendence.types import TrimmedStr
from ft_transcendence.utils import time_now


class ReplyBase(SQLModel):
    # TrimmedStr strips leading/trailing whitespace before validating length (1..255 chars).
    # sa_type=Text stores the content as PostgreSQL TEXT rather than a fixed-length VARCHAR.
    content: TrimmedStr = Field(sa_type=Text, min_length=1, max_length=255)


class ReplyCreate(ReplyBase):
    # Request body schema for creating a reply; inherits validated `content` from ReplyBase.
    pass


class ReplyAuthorRead(SQLModel):
    # Embedded author summary returned inside every ReplyRead response.
    account_id: int
    display_name: str
    avatar_url: str


class ReplyRead(ReplyBase):
    # Public response schema for a single reply attached to a comment.
    id: int
    comment_id: int
    creation_date: datetime
    author: ReplyAuthorRead


class PaginatedReplies(SQLModel):
    # Cursor-paginated list of replies returned by GET /comments/{comment_id}/replies.
    replies: list[ReplyRead]
    cursor: str | None


class Reply(IdMixin, ReplyBase, table=True):
    # Dedicated database table for 1-level replies; each row belongs to one parent Comment (no nested replies).
    __tablename__ = "replies"

    # Author of the reply; deleting the account cascades and removes their replies.
    user_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    # Parent comment ID; indexed for fast lookup and cascades when the parent comment is deleted.
    comment_id: int = Field(foreign_key="comments.id", ondelete="CASCADE", index=True)
    # UTC timestamp set automatically when the row is created; used for thread ordering & cursor pagination.
    creation_date: datetime = Field(default_factory=time_now)
