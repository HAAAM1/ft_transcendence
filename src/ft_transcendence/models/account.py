from ft_transcendence.models.id import IdUuid
from ft_transcendence import database
from datetime import datetime
from pydantic import EmailStr
from sqlmodel import SQLModel, Field

from ft_transcendence.utils import time_now

class Account(IdUuid, SQLModel, table=True):
    __tablename__ = "accounts"

    username:str = Field(unique=True, max_length=50, min_length=7)
    email:EmailStr = Field(unique=True, max_length=255)
    firstname:str = Field(min_length=7, max_length=18)
    lastname:str = Field(min_length=7, max_length=18)
    birthdate:datetime
    avatar_url:str = "default.png"
    password_hash:str
    creation_date:datetime = Field(default_factory=time_now)