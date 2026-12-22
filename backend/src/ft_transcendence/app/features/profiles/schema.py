from pydantic import field_validator
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.types import TrimmedStr
from ft_transcendence.app.features.friends.enums import (
    FriendshipDirection,
    FriendshipStatus,
)


class ProfileBase(SQLModel):
    display_name: TrimmedStr = Field(min_length=1, max_length=50)


class ProfileCreate(ProfileBase):
    pass


class ProfileUpdate(SQLModel):
    display_name: TrimmedStr = Field(default=None, min_length=1, max_length=50)
    bio: TrimmedStr | None = Field(default=None, min_length=1, max_length=150)

    @field_validator("display_name")
    @classmethod
    def validate_display_name(cls, value):
        if value is None:
            raise ValueError("Display name cannot be null")
        return value


class ProfileRead(ProfileBase):
    account_id: int
    avatar_url: str | None
    bio: TrimmedStr | None = Field(max_length=150)

    friendship_id: int | None = None
    friendship_status: FriendshipStatus | None = None
    friendship_direction: FriendshipDirection | None = None
    friends_count: int = 0


class PaginatedProfiles(SQLModel):
    profiles: list[ProfileRead]
    cursor: int | None
    limit: int
