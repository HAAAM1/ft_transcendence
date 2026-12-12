from sqlmodel import Field, SQLModel

from ft_transcendence.models.id import IdUuid


class Role(IdUuid, SQLModel, table=True):
    __tablename__ = "role"

    name: str = Field(max_length=50, unique=True)
