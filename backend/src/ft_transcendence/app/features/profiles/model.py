from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship

from ft_transcendence.app.common.types import TrimmedStr
from ft_transcendence.app.features.profiles.schema import ProfileBase
from ft_transcendence.app.features.uploads.model import UploadedFile

if TYPE_CHECKING:
    from ft_transcendence.app.features.accounts.model import Account


class Profile(ProfileBase, table=True):
    __tablename__ = "profiles"

    account_id: int = Field(
        default=None,
        foreign_key="accounts.id",
        ondelete="CASCADE",
        primary_key=True,
    )
    bio: TrimmedStr | None = Field(max_length=150)
    account: Account = Relationship(back_populates="profile")
    avatar: UploadedFile | None = Relationship(
        sa_relationship_kwargs={"lazy": "selectin"}
    )

    @property
    def avatar_url(self) -> str | None:
        if self.avatar is None or self.avatar.deleted:
            return None
        return f"/accounts/{self.account_id}/profiles/avatar?v={self.avatar.path}"
