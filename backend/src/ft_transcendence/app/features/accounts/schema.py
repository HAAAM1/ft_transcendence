from datetime import datetime

from pydantic import EmailStr
from sqlmodel import Field, SQLModel

from ft_transcendence.app.features.profiles.schema import ProfileCreate, ProfileRead
from ft_transcendence.app.features.authorization.schema import RoleRead


class AccountBase(SQLModel):
    email: EmailStr = Field(max_length=255, unique=True, index=True)


class AccountCreate(AccountBase, ProfileCreate):
    password: str = Field(min_length=12, max_length=128)


class AccountRead(AccountBase):
    created_at: datetime
    id: int
    profile: ProfileRead
    role: RoleRead | None


class AccountDelete(SQLModel):
    password: str | None = None 


class AccountUpdate(SQLModel):
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=12, max_length=128)


class PaginatedAccounts(SQLModel):
    accounts: list[AccountRead]
    cursor: str | None


class PasswordChange(SQLModel):
    old_password: str
    new_password: str = Field(min_length=12, max_length=128)
