from ft_transcendence.utils import time_now
from datetime import datetime
from ft_transcendence.config import get_settings
from datetime import date

from sqlmodel import Field, SQLModel


class ProfileBase(SQLModel):
    firstname: str = Field(max_length=50)
    lastname: str = Field(max_length=50)
    avatar_url: str = Field(
        default_factory=lambda: get_settings().pr_avatar_default_url,
        max_length=255
    )

class ProfileCreate(ProfileBase):
    pass

class ProfileUpdate(SQLModel):
    firstname: str | None = Field(default=None, max_length=50)
    lastname: str | None = Field(default=None, max_length=50)
    avatar_url: str | None = Field(default=None, max_length=255)

class ProfileRead(ProfileBase):
    pass

class Profile(ProfileBase, table=True):
    __tablename__ = "profiles"

    user_id: str = Field(
        foreign_key="accounts.id",
        ondelete="CASCADE",
        primary_key=True,
    )
