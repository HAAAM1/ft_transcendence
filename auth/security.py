from datetime import datetime, timedelta, timezone
from fastapi import Cookie, Depends, HTTPException
from passlib.context import CryptContext
from .config import ACCESS_SESSION_EXPIRE_MINUTES
from .database import get_db
from .models import User, Session
import secrets

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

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

def cleanup_expired_sessions(db: Session) -> int:
    now = datetime.now(timezone.utc)
    expired = db.query(Session).filter(Session.expires_at < now).all()
    count = len(expired)
    for exp in expired:
        db.delete(exp)
    db.commit()
    return count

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
    return user
