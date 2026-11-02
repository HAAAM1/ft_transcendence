from ft_transcendence.models.id import IdUuid
from sqlalchemy import CheckConstraint
from enum import StrEnum, auto
from sqlalchemy import Text
from datetime import datetime
from ft_transcendence.utils import time_now
from sqlmodel import SQLModel, Field, text

class FrienshipStatus(StrEnum):
    pending = auto()
    accepted = auto()
    rejected = auto()
    blocked = auto()


class FriendshipCreate(SQLModel):
    addressee_id: str


class FriendshipRead(SQLModel):
    requester_id: str
    addressee_id: str
    status: FrienshipStatus
    creation_date: datetime

class Friendship(IdUuid, SQLModel, table=True):
    __tablename__ = "friendships"

    __table_args__ = (
        CheckConstraint(
            "requester_id != addressee_id", 
            name="check_teams_are_different"
        ),
    )
    requester_id: str = Field(foreign_key="accounts.id", ondelete="CASCADE", primary_key=True)
    addressee_id: str = Field(foreign_key="accounts.id", ondelete="CASCADE", primary_key=True)
    status: FrienshipStatus | None = Field(default=FrienshipStatus.pending)
    creation_date:datetime = Field(default_factory=time_now)
