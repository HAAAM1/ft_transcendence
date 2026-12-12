from ft_transcendence.utils import time_now
from ft_transcendence.config import get_settings
# from ft_transcendence.models.account import Account
from sqlmodel import Field, SQLModel, Relationship
import uuid

class ProfileBase(SQLModel):
    display_name: str = Field(min_length=1, max_length=50)


class ProfileCreate(ProfileBase):
    pass


class ProfileUpdate(SQLModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=50)


class ProfileRead(ProfileBase):
    account_id: str
    avatar_url: str


class PaginatedProfiles(SQLModel):
    profiles: list[ProfileRead]
    total: int
    offset: int
    limit: int


class Profile(ProfileBase, table=True):
    __tablename__ = "profiles"

    account_id: uuid.UUID = Field(
        default=None,
        foreign_key="accounts.id",
        ondelete="CASCADE",
        primary_key=True,
    )
    account: "Account" = Relationship(
    back_populates="profile"
    )
    avatar_url: str = Field(
        default_factory=lambda: get_settings().pr_avatar_default_url,
        max_length=255,
    )
