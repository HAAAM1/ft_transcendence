from datetime import datetime
from enum import StrEnum, auto

from sqlalchemy import CheckConstraint, Index, func
from sqlmodel import Field, SQLModel

from ft_transcendence.models.id import IdUuid
from ft_transcendence.utils import time_now
import uuid

class FriendshipStatus(StrEnum):
    pending = auto()
    accepted = auto()


class FriendshipCreate(SQLModel):
    addressee_id: str


class FriendshipRead(SQLModel):
    id: str
    requester_id: str
    addressee_id: str
    status: FriendshipStatus
    created_at: datetime


class PaginatedFriendships(SQLModel):
    friendships: list[FriendshipRead]
    next_cursor: str | None


class Friendship(IdUuid, SQLModel, table=True):
    __tablename__ = "friendships"

    __table_args__ = (
        CheckConstraint(
            "requester_id != addressee_id",
            name="ck_friendships_different_accounts",
        ),
    )
    requester_id: uuid.UUID = Field(
        foreign_key="accounts.id",
        ondelete="CASCADE",
        index=True,
    )
    addressee_id: uuid.UUID = Field(
        foreign_key="accounts.id",
        ondelete="CASCADE",
        index=True,
    )
    status: FriendshipStatus = Field(default=FriendshipStatus.pending)
    created_at: datetime = Field(default_factory=time_now)


Index(
    "uq_friendships_account_pair",
    func.least(Friendship.requester_id, Friendship.addressee_id),
    func.greatest(Friendship.requester_id, Friendship.addressee_id),
    unique=True,
)
