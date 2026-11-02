from ft_transcendence.utils import time_now
from ft_transcendence.config import get_settings

from sqlmodel import Field, SQLModel


class ProfileBase(SQLModel):
    firstname: str = Field(max_length=50)
    lastname: str = Field(max_length=50)


class ProfileCreate(ProfileBase):
    pass


class ProfileUpdate(SQLModel):
    firstname: str | None = Field(default=None, max_length=50)
    lastname: str | None = Field(default=None, max_length=50)
    avatar_url: str | None = Field(default=None, max_length=255)


class ProfileRead(ProfileBase):
    user_id: str
    avatar_url: str


class PaginatedProfiles(SQLModel):
    profiles: list[ProfileRead]
    total: int
    offset: int
    limit: int


class Profile(ProfileBase, table=True):
    __tablename__ = "profiles"

    user_id: str | None = Field(
        default=None,
        foreign_key="accounts.id",
        ondelete="CASCADE",
        primary_key=True,
    )
    avatar_url: str = Field(
        default_factory=lambda: get_settings().pr_avatar_default_url,
        max_length=255,
    )
