from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.id import IdMixin


class Role(IdMixin, SQLModel, table=True):
    __tablename__ = "role"

    name: str = Field(max_length=50, unique=True)


class Permission(IdMixin, SQLModel, table=True):
    __tablename__ = "permission"

    name: str = Field(max_length=100, unique=True)


class RolePermission(SQLModel, table=True):
    __tablename__ = "role_permission"

    role_id: int = Field(
        foreign_key="role.id",
        ondelete="CASCADE",
        primary_key=True,
    )
    permission_id: int = Field(
        foreign_key="permission.id",
        ondelete="CASCADE",
        primary_key=True,
    )
