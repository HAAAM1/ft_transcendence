from datetime import datetime

from sqlalchemy import CheckConstraint, Index, func
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.features.friends.schema import FriendshipStatus


class Friendship(IdMixin, SQLModel, table=True):
    __tablename__ = "friendships"

    __table_args__ = (
        CheckConstraint(
            "requester_id != addressee_id",
            name="ck_friendships_different_accounts",
        ),
    )
    requester_id: int = Field(
        foreign_key="accounts.id",
        ondelete="CASCADE",
        index=True,
    )
    addressee_id: int = Field(
        foreign_key="accounts.id",
        ondelete="CASCADE",
        index=True,
    )
    status: FriendshipStatus = Field(default=FriendshipStatus.pending)
    created_at: datetime = Field(default_factory=time_now)


Index(
    "uq_friendships_account_pair",
    func.least(Friendship.requester_id, Friendship.addressee_id),
    func.greatest(Friendship.requester_id, Friendship.addressee_id),
    unique=True,
)
