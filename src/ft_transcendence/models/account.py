from sqlmodel import Relationship
from ft_transcendence.models.profile import Profile
from ft_transcendence.utils import time_now
from datetime import datetime


from pydantic import EmailStr
from sqlmodel import Field, SQLModel
from ft_transcendence.models.id import IdUuid


class AccountBase(SQLModel):
    username: str = Field(min_length=7, max_length=18, unique=True, index=True)
    email: EmailStr = Field(
        max_length=255, unique=True, index=True
    )

class AccountCreate(AccountBase):
    password: str = Field(min_length=12, max_length=128)


class AccountRead(AccountBase):
    created_at: datetime
    id: str



class AccountUpdate(SQLModel):
    username: str | None = Field(
        default=None, min_length=7, max_length=18
    )
    email: EmailStr | None = Field(default=None, max_length=255)


class PaginatedAccounts(SQLModel):
    accounts: list[AccountRead]
    cursor: str | None


class PasswordChange(SQLModel):
    old_password: str
    new_password: str = Field(min_length=12, max_length=128)


class Account(IdUuid, AccountBase, table=True):
    __tablename__ = "accounts"

    password_hash: str = Field(max_length=1255)
    role_id: str | None = Field(default=None, foreign_key="role.id")
    profile : Profile = Relationship()
    created_at : datetime = Field(
        default_factory=time_now
    )
   

