from ft_transcendence import database
from sqlalchemy import text
from datetime import datetime
from pydantic import EmailStr
from sqlmodel import SQLModel, Field

from ft_transcendence.utils import time_now

class Account(SQLModel, table=True):
    __tablename__ = "accounts"

    # id :int | None = Field(default=None, primary_key=True)
    id: str | None = Field(
        default=None,
        primary_key=True,
        #for sqlit only
        sa_column_kwargs={
            "server_default": text("hex(randomblob(16))")
        }
    )
    username:str = Field(unique=True, max_length=50, min_length=7)
    email:EmailStr = Field(unique=True, max_length=255)
    firstname:str = Field(min_length=7, max_length=18)
    lastname:str = Field(min_length=7, max_length=18)
    birthdate:datetime
    avatar_url:str = "default.png"
    password_hash:str
    creation_date:datetime = Field(default_factory=time_now)