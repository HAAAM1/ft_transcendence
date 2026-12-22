from datetime import datetime
from enum import StrEnum, auto

from sqlmodel import SQLModel

from ft_transcendence.app.features.profiles.schema import ProfileRead


class FriendshipStatus(StrEnum):
    pending = auto()
    accepted = auto()


class FriendshipSort(StrEnum):
    asc = auto()
    desc = auto()


class FriendshipDirection(StrEnum):
    sent = auto()
    received = auto()


class FriendshipCreate(SQLModel):
    addressee_id: int


class FriendshipRead(SQLModel):
    id: int
    profile: ProfileRead
    requester_id: int
    addressee_id: int
    status: FriendshipStatus
    created_at: datetime


class PaginatedFriendships(SQLModel):
    friendships: list[FriendshipRead]
    next_cursor: str | None
