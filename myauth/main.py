from fastapi import FastAPI
from sqlalchemy import create_engine , Column, Integer, String
from sqlalchemy.orm import declarative_base , sessionmaker 

engine = create_engine("sqlite:///./users.db")
Base = declarative_base()
SessionLocal = sessionmaker(bind=engine)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True , index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
