from datetime import datetime
from sqlmodel import Field, SQLModel

from ft_transcendence.models.id import IdMixin
from ft_transcendence.utils import time_now



class PermissionRestrictionCreate(SQLModel):
    account_id: int = Field(gt=0)
    permission_ids: list[int] = Field(min_length=1)
    reason: str = Field(min_length=1, max_length=1000)
    duration_hours: int = Field(gt=0)

class PermissionRestrictionUpdate(SQLModel):
    duration_hours: int = Field(gt=0)

class PermissionRestriction(IdMixin, SQLModel, table=True):
    __tablename__ = "permission_restrictions"

    account_id: int = Field(index=True)

    permission_id: int = Field(
        foreign_key="permission.id",
        index=True,
    )

    reason: str = Field(max_length=1000)

    created_at: datetime = Field(default_factory=time_now)
    expires_at: datetime

    lifted_at: datetime | None = Field(default=None)