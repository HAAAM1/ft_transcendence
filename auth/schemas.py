from pydantic import BaseModel , ConfigDict
from datetime import datetime

class UserRegister(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class UserUpdate(BaseModel):
    bio: str | None = None
    avatar_url: str | None = None

class UserPublic(BaseModel):
    # model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    bio: str | None
    avatar_url: str | None
    created_at: datetime