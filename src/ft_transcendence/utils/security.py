from ft_transcendence.models.session import AuthSession
from ft_transcendence.models.account import Account
from ft_transcendence.config import get_settings
from ft_transcendence.database import get_db
from ft_transcendence.utils import time_now
from fastapi import Cookie, HTTPException
from pwdlib import PasswordHash
from datetime import timedelta
from sqlmodel import Session
from sqlmodel import select
from fastapi import Depends
import secrets
import hashlib


password_hasher = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hasher.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    return password_hasher.verify(password, password_hash)

def generate_session_token() -> str:
    return secrets.token_urlsafe(32)

def hash_session_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

def create_session(
    account_id: str,
    db: Session,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> tuple[AuthSession, str]:

    token = generate_session_token()
    token_hash = hash_session_token(token)
    now = time_now()

    expires_at = now + timedelta(
        minutes=get_settings().auth_session_expire_minutes
    )

    new_session = AuthSession(
        account_id=account_id,
        token_hash=token_hash,
        ip_address=ip_address,
        user_agent=user_agent,
        created_at=now,
        expires_at=expires_at,
    )
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return new_session, token


def get_current_session(
    session_token: str | None = Cookie(default=None, alias="session_id"),
    db: Session = Depends(get_db),
) -> AuthSession:
    
    if session_token is None:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated",
        )
    token_hash = hash_session_token(session_token)
    statement = select(AuthSession).where(
        AuthSession.token_hash == token_hash
    )
    auth_session = db.exec(statement).first()                                                   
    if auth_session is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid session",
        )
    if auth_session.expires_at <= time_now():
        db.delete(auth_session)
        db.commit()

        raise HTTPException(
            status_code=401,
            detail="Session expired",
        )
    return auth_session

def get_current_account(
    auth_session: AuthSession = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> Account:
    account = db.get(Account, auth_session.account_id)

    if account is None:
        raise HTTPException(
            status_code=401,
            detail="Account not found",
        )

    return account