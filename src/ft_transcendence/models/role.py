from sqlmodel import Field, SQLModel

from ft_transcendence.models.id import IdMixin


class RoleRead(SQLModel):
    id: int
    name: str


class Role(IdMixin, SQLModel, table=True):
    __tablename__ = "role"

    name: str = Field(max_length=50, unique=True)
