from datetime import datetime
from typing import Annotated

from pydantic import EmailStr, StringConstraints, ValidationInfo, field_validator
from sqlmodel import Field, SQLModel

from ft_transcendence.app.features.authorization.schema import RoleRead
from ft_transcendence.app.features.profiles.schema import ProfileCreate, ProfileRead

Password = Annotated[str, StringConstraints(min_length=8, max_length=128)]


class AccountBase(SQLModel):
    email: EmailStr = Field(max_length=255, unique=True, index=True)


class AccountCreate(AccountBase, ProfileCreate):
    password: Password


class AccountRead(AccountBase):
    created_at: datetime
    id: int
    profile: ProfileRead
    role: RoleRead | None


class AccountDelete(SQLModel):
    password: str | None = None 


class AccountUpdate(SQLModel):
    email: EmailStr = Field(max_length=255)
    password: Password


class PaginatedAccounts(SQLModel):
    accounts: list[AccountRead]
    cursor: str | None


class PasswordChange(SQLModel):
    old_password: str = Field(min_length=1)
    new_password: Password

    @field_validator("new_password")
    @classmethod
    def different_password(cls, value: str, info: ValidationInfo) -> str:
        if value == info.data.get("old_password"):
            raise ValueError("New password must differ from the current password")
        return value
