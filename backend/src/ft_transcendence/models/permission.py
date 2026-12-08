from sqlmodel import Field, SQLModel

from ft_transcendence.models.id import IdMixin


class Permission(IdMixin, SQLModel, table=True):
    __tablename__ = "permission"

    name: str = Field(max_length=100, unique=True)
