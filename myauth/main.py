from fastapi import FastAPI
from sqlalchemy import create_engine , Column, Integer, String
from sqlalchemy.orm import declarative_base , sessionmaker 
from passlib.context import CryptContext


engine = create_engine("sqlite:///./users.db")
Base = declarative_base()
SessionLocal = sessionmaker(bind=engine)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True , index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)

Base.metadata.create_all(bind=engine)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Auth server is running"}

@app.get("/test-hash")
def test_hash():
    hashed = get_password_hash("anas")
    return {"original": "anas", "hashed": hashed}