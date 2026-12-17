from sqlmodel import Field, SQLModel

from ft_transcendence.models.id import IdMixin
from enum import StrEnum, auto
from datetime import datetime
from ft_transcendence.utils import time_now

class LocationStatus(StrEnum):
    logged = auto()
    created = auto()
    deleted = auto()

class SessionLocation(IdMixin, SQLModel, table=True):
    __tablename__ = "session_locations"

    country: str | None = Field(default=None, max_length=255)
    country_code: str | None = Field(default=None, max_length=2)
    city: str | None = Field(default=None, max_length=255)
    latitude: float | None = Field(default=None)
    longitude: float | None = Field(default=None)
    created_at : datetime = Field(
            default_factory=time_now
        )
    status : LocationStatus = Field()