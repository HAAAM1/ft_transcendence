from sqlmodel import Field, SQLModel
import uuid

class RolePermission(SQLModel, table=True):
    __tablename__ = "role_permission"

    role_id: uuid.UUID = Field(
        foreign_key="role.id",
        ondelete="CASCADE",
        primary_key=True,
    )
    permission_id: uuid.UUID = Field(
        foreign_key="permission.id",
        ondelete="CASCADE",
        primary_key=True,
    )
