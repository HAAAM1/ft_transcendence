from typing import TYPE_CHECKING, Optional

from pydantic import field_validator

from ft_transcendence.config import get_settings
from ft_transcendence.types import TrimmedStr
from sqlmodel import Field, SQLModel, Relationship

if TYPE_CHECKING:
    from ft_transcendence.models.account import Account
    from ft_transcendence.models.uploadedFile import UploadedFile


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
    cursor: int | None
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
    account: "Account" = Relationship(back_populates="profile")
    avatar: Optional["UploadedFile"] = Relationship(
        back_populates="profile", sa_relationship_kwargs={"lazy": "selectin"}
    )

    @property
    def avatar_url(self) -> str:
        if self.avatar is None or self.avatar.deleted:
            return get_settings().pr_avatar_default_url
        return f"/accounts/{self.account_id}/profiles/avatar"
