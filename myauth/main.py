from datetime import time
import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
from fastapi import Cookie, Depends, FastAPI ,HTTPException, Response
from fastapi.security import OAuth2PasswordRequestForm , OAuth2PasswordBearer
from sqlalchemy import ForeignKey, create_engine , Column, Integer, String , DateTime
from sqlalchemy.orm import declarative_base , sessionmaker , Session
from passlib.context import CryptContext
from pydantic import BaseModel 
import secrets

load_dotenv()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_SESSION_EXPIRE_MINUTES = int(os.getenv("ACCESS_SESSION_EXPIRE_MINUTES"))

engine = create_engine("sqlite:///./users.db")
Base = declarative_base()
DBSession = sessionmaker(bind=engine)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True , index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)

class Session(Base):
    __tablename__ = "sessions"
    id = Column(String, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    expires_at = Column(DateTime)

Base.metadata.create_all(bind=engine)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_db():
    db = DBSession()
    try:
        yield db
    finally:
        db.close()

def hash_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(real_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(real_password, hashed_password)

def create_session(user_id: int, db: Session) -> str:
    session_id = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_SESSION_EXPIRE_MINUTES)
    new_session = Session(id=session_id, user_id=user_id, expires_at=expires_at)
    db.add(new_session)
    db.commit()
    return session_id

def get_current_user(session_id: str | None = Cookie(default=None), db: Session = Depends(get_db)) -> User:
    if session_id is None:
        raise HTTPException(status_code=401 , detail="not authenticated")
    sess = db.query(Session).filter(Session.id == session_id).first()
    if sess is None:
        raise HTTPException(status_code=401, detail="Invalid session")
    if sess.expires_at < datetime.now(timezone.utc).replace(tzinfo=None):
        db.delete(sess)
        db.commit()
        raise HTTPException(status_code=401 , details="Session expired")
    user = db.query(User).filter(User.id == sess.user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    print(ACCESS_SESSION_EXPIRE_MINUTES)
    return user
    

app = FastAPI()

class UserRegister(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

@app.post("/register")
def register_user(user: UserRegister, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.username == user.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")
    hashed_password = hash_password_hash(user.password)
    new_user = User(username=user.username, password_hash=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User registered successfully", "user_id": new_user.id , "username": new_user.username}

@app.post("/login")
def login(response: Response, form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    session_id = create_session(user.id, db)
    response.set_cookie(key="session_id", value=session_id, httponly=True , max_age=ACCESS_SESSION_EXPIRE_MINUTES * 60)
    return {"message": "Login successful", "user_id": user.id , "username": user.username}

@app.post("/logout")
def logout( response: Response, session_id: str | None = Cookie(default=None), db: Session = Depends(get_db)):
    if session_id:
        sess = db.query(Session).filter(Session.id == session_id).first()
        if sess:
            db.delete(sess)
            db.commit()
    response.delete_cookie("session_id")
    return {"message" : "Logged out"}
    
@app.get("/users/me")
def read_users_me(current_user: User = Depends(get_current_user)):
    return {"id": current_user.id, "username": current_user.username}
