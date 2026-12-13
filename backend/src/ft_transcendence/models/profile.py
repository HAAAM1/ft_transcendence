from pydantic import field_validator

from ft_transcendence.utils import time_now
from ft_transcendence.config import get_settings
from ft_transcendence.types import TrimmedStr
# from ft_transcendence.models.account import Account
from sqlmodel import Field, SQLModel, Relationship

class ProfileBase(SQLModel):
    display_name: TrimmedStr = Field(min_length=1, max_length=50)



class ProfileCreate(ProfileBase):
    pass


class ProfileUpdate(SQLModel):
    display_name: TrimmedStr  = Field(default=None, min_length=1, max_length=50)
    bio: TrimmedStr | None = Field(default=None, min_length=1, max_length=150)
    @field_validator("display_name")
    @classmethod
    def validate_display_name(cls, value):
        if value is None:
            raise ValueError("Display name cannot be null")
        return value
    


class ProfileRead(ProfileBase):
    account_id: int
    avatar_url: str
    bio: TrimmedStr | None = Field(max_length=150)


class PaginatedProfiles(SQLModel):
    profiles: list[ProfileRead]
    total: int
    offset: int
    limit: int


class Profile(ProfileBase, table=True):
    __tablename__ = "profiles"

    account_id: int = Field(
        default=None,
        foreign_key="accounts.id",
        ondelete="CASCADE",
        primary_key=True,
    )
    bio: TrimmedStr | None = Field(max_length=150)
    account: "Account" = Relationship(
    back_populates="profile"
    )
    avatar_url: str = Field(
        default_factory=lambda: get_settings().pr_avatar_default_url,
        max_length=255,
    )
