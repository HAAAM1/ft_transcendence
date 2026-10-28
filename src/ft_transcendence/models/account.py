from email_validator import validate_email
from ft_transcendence.config.config import get_settings
from datetime import datetime

from pydantic import EmailStr
from sqlmodel import Field, SQLModel
from ft_transcendence.models.id import IdUuid


from ft_transcendence.models.id import IdUuid


class AccountBase(SQLModel):
    username: str = Field(min_length=7, max_length=18)
    email: EmailStr = Field(max_length=255)


class AccountCreate(AccountBase):
    password: str = Field(min_length=12, max_length=128)


class AccountRead(AccountBase):
    pass


class AccountUpdate(SQLModel):
    username: str | None = Field(
        default=None, min_length=7, max_length=18
    )
    email: EmailStr | None = Field(default=None, max_length=255)


class PasswordChange(SQLModel):
    old_password: str
    new_password: str = Field(min_length=12, max_length=128)


class AccountRoleUpdate(SQLModel):
    role_id: str


class Account(IdUuid, SQLModel, table=True):
    __tablename__ = "accounts"

    username: str = Field(min_length=7, max_length=18, unique=True, index=True)
    email: EmailStr = Field(
        max_length=255, unique=True, index=True
    )
    password_hash: str | None = Field(default=None, max_length=255)
    role_id: str | None = Field(default=None, foreign_key="role.id") 

