from datetime import datetime

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, SQLModel

from ft_transcendence.models.id import IdMixin
from ft_transcendence.utils import time_now


class BookmarkStatus(SQLModel):
    # JSON response returned right after a user bookmarks a post.
    post_id: int
    bookmarked: bool


class Bookmark(IdMixin, SQLModel, table=True):
    # Database table storing one row per (post_id, account_id) bookmark pair.
    __tablename__ = "bookmarks"

    # Foreign key to the bookmarked post; deleting the post automatically removes its bookmarks.
    post_id: int = Field(foreign_key="posts.id", ondelete="CASCADE", index=True)
    # Foreign key to the user who saved the post; deleting the account automatically removes their bookmarks.
    account_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE", index=True)
    # UTC timestamp used to sort saved bookmarks newest-first and build keyset pagination cursors.
    created_at: datetime = Field(default_factory=time_now)

    __table_args__ = (
        # Database-level guard ensuring the same account cannot bookmark the same post more than once.
        UniqueConstraint(
            "post_id",
            "account_id",
            name="uq_bookmarks_post_id_account_id",
        ),
    )
