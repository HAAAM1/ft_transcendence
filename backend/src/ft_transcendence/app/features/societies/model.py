from datetime import datetime
from enum import StrEnum
from typing import Optional

from sqlalchemy import Text, UniqueConstraint
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.types import TrimmedStr
from ft_transcendence.app.common.utils import time_now


class SocietyRole(StrEnum):
    owner = "owner"
    moderator = "moderator"
    member = "member"


class SocietyBase(SQLModel):
    name: TrimmedStr = Field(min_length=2, max_length=80, unique=True, index=True)
    description: Optional[TrimmedStr] = Field(default=None, sa_type=Text, max_length=500)
    is_public: bool = Field(default=True)


class Society(IdMixin, SocietyBase, table=True):
    __tablename__ = "societies"

    owner_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE", index=True)
    created_at: datetime = Field(default_factory=time_now)
    updated_at: datetime = Field(default_factory=time_now)


class SocietyMember(IdMixin, SQLModel, table=True):
    __tablename__ = "society_members"

    society_id: int = Field(foreign_key="societies.id", ondelete="CASCADE", index=True)
    account_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE", index=True)
    role: SocietyRole = Field(default=SocietyRole.member)
    joined_at: datetime = Field(default_factory=time_now)

    __table_args__ = (
        UniqueConstraint(
            "society_id",
            "account_id",
            name="uq_society_members_society_account",
        ),
    )


class SocietyMessageBase(SQLModel):
    content: TrimmedStr = Field(sa_type=Text, min_length=1, max_length=500)


class SocietyMessage(IdMixin, SocietyMessageBase, table=True):
    __tablename__ = "society_messages"

    society_id: int = Field(foreign_key="societies.id", ondelete="CASCADE", index=True)
    sender_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE", index=True)
    created_at: datetime = Field(default_factory=time_now)
