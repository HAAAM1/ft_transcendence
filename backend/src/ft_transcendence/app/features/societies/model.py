from datetime import datetime
from enum import StrEnum

from sqlalchemy import DateTime, Index, Text, UniqueConstraint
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
    description: TrimmedStr | None = Field(default=None, sa_type=Text, max_length=500)
    is_public: bool = Field(default=True)


class Society(IdMixin, SocietyBase, table=True):
    __tablename__ = "societies"
    __table_args__ = (
        Index("ix_societies_public_created", "is_public", "created_at", "id"),
        Index("ix_societies_created", "created_at", "id"),
    )

    owner_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE", index=True)
    created_at: datetime = Field(
        default_factory=time_now,
        sa_type=DateTime(timezone=True),
    )
    updated_at: datetime = Field(
        default_factory=time_now,
        sa_type=DateTime(timezone=True),
    )


class SocietyMember(IdMixin, SQLModel, table=True):
    __tablename__ = "society_members"

    society_id: int = Field(foreign_key="societies.id", ondelete="CASCADE", index=True)
    account_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE", index=True)
    role: SocietyRole = Field(default=SocietyRole.member)
    joined_at: datetime = Field(
        default_factory=time_now,
        sa_type=DateTime(timezone=True),
    )

    __table_args__ = (
        UniqueConstraint(
            "society_id",
            "account_id",
            name="uq_society_members_society_account",
        ),
        Index("ix_society_members_society_joined", "society_id", "joined_at", "id"),
        Index("ix_society_members_account_society", "account_id", "society_id"),
    )
