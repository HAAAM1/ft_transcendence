from sqlmodel import Field, SQLModel
<<<<<<< HEAD

=======
import uuid
>>>>>>> integration/backend-router

class RolePermission(SQLModel, table=True):
    __tablename__ = "role_permission"

<<<<<<< HEAD
    role_id: str = Field(
=======
    role_id: uuid.UUID = Field(
>>>>>>> integration/backend-router
        foreign_key="role.id",
        ondelete="CASCADE",
        primary_key=True,
    )
<<<<<<< HEAD
    permission_id: str = Field(
=======
    permission_id: uuid.UUID = Field(
>>>>>>> integration/backend-router
        foreign_key="permission.id",
        ondelete="CASCADE",
        primary_key=True,
    )
