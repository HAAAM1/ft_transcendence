from datetime import datetime

from sqlalchemy import UniqueConstraint
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now


class APIKey(IdMixin, SQLModel, table=True):
    __tablename__ = "api_keys"
    __table_args__ = (
        UniqueConstraint(
            "account_id",
            "name",
            name="uq_api_keys_account_id_name",
        ),
    )

    name: str = Field(max_length=50)
    key_hash: str = Field(unique=True, index=True, max_length=64)
    account_id: int = Field(foreign_key="accounts.id", ondelete="CASCADE", index=True)
    created_at: datetime = Field(default_factory=time_now)
