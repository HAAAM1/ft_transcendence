from sqlalchemy import ForeignKey, Column, Integer, String , DateTime
from datetime import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True , index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
    bio = Column(String)
    avatar_url = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow) 

class Session(Base):
    __tablename__ = "sessions"
    id = Column(String, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    expires_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
