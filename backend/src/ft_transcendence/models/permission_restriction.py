from datetime import datetime
from sqlmodel import Field, SQLModel

from ft_transcendence.models.id import IdMixin
from ft_transcendence.utils import time_now


class PermissionRestriction(IdMixin, SQLModel, table=True):
    __tablename__ = "permission_restrictions"

    account_id: int = Field(index=True)

    permission_id: int = Field(
        foreign_key="permission.id",
        index=True,
    )

    created_by: int
    reason: str = Field(max_length=1000)

    created_at: datetime = Field(default_factory=time_now)
    expires_at: datetime

    lifted_at: datetime | None = Field(default=None)
    lifted_by: int | None = Field(default=None)