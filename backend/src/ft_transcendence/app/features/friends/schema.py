from datetime import datetime

from sqlmodel import SQLModel

from ft_transcendence.app.features.friends.enums import (
    FriendshipDirection,
    FriendshipSort,
    FriendshipStatus,
)
from ft_transcendence.app.features.profiles.schema import ProfileRead

__all__ = [
    "FriendshipCreate",
    "FriendshipDirection",
    "FriendshipRead",
    "FriendshipSort",
    "FriendshipStatus",
    "PaginatedFriendships",
]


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
