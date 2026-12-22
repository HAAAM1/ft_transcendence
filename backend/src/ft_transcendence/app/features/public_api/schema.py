from sqlalchemy import Text
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.types import TrimmedStr


class PublicPostReplace(SQLModel):
    content: TrimmedStr = Field(sa_type=Text, min_length=1, max_length=255)
