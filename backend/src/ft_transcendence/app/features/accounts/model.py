from datetime import datetime

from sqlmodel import Field, Relationship

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.features.accounts.schema import AccountBase
from ft_transcendence.app.features.authorization.model import Role
from ft_transcendence.app.features.profiles.model import Profile
from ft_transcendence.app.features.auth.model import ExternalIdentity 


class Account(IdMixin, AccountBase, table=True):
    __tablename__ = "accounts"

    password_hash: str = Field(max_length=1255)
    role_id: int | None = Field(default=None, foreign_key="role.id")
    role: Role = Relationship()
    profile: Profile | None = Relationship(
        back_populates="account",
        cascade_delete=True,
    )
    created_at: datetime = Field(default_factory=time_now)

    external_identities: list["ExternalIdentity"] = Relationship(
        back_populates="account"
    )
