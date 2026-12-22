from datetime import datetime

from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now


class ProfileVisit(IdMixin, SQLModel, table=True):
    __tablename__ = "profile_visits"

    visitor_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    profile_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE")
    created_at: datetime = Field(default_factory=time_now)
