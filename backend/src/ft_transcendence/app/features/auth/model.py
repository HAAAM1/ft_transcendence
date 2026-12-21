from datetime import datetime

from sqlalchemy import DateTime
from sqlmodel import Field, SQLModel , Relationship
from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now
from ft_transcendence.models.account import Account


class AuthSession(IdMixin, SQLModel, table=True):
    __tablename__ = "sessions"

    account_id: int = Field(
        foreign_key="accounts.id", ondelete="CASCADE", index=True
    )

    token_hash: str = Field(max_length=128, unique=True, index=True)
    ip_address: str | None = Field(default=None, max_length=45)
    user_agent: str | None = Field(default=None, max_length=512)
    created_at: datetime = Field(
        default_factory=time_now,
        sa_type=DateTime(timezone=True),
    )
    expires_at: datetime = Field(index=True, sa_type=DateTime(timezone=True))

class ExternalIdentity(IdMixin,SQLModel, table=True):
    __tablename__ = "external_identities"

    provider: str
    provider_user_id: str = Field(unique=True, index=True)

    account_id: int = Field(foreign_key="accounts.id")
    account: Account = Relationship(back_populates="external_identities")