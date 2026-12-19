from sqlmodel import Field, Relationship

from ft_transcendence.app.common.types import TrimmedStr
from ft_transcendence.app.core.config import get_settings
from ft_transcendence.app.features.profiles.schema import ProfileBase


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
    avatar_url: str = Field(
        default_factory=lambda: get_settings().pr_avatar_default_url,
        max_length=255,
    )
