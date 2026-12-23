import hashlib
import secrets
from datetime import timedelta

from pwdlib import PasswordHash
from sqlmodel import Session

from ft_transcendence.app.core.config import get_settings
from ft_transcendence.app.features.auth.model import AuthSession
from ft_transcendence.app.common.utils import time_now

password_hasher = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hasher.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    return password_hasher.verify(password, password_hash)

def generate_secure_token() -> str:
    return secrets.token_urlsafe(32)

def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()

def create_session(
    account_id: int,
    db: Session,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> tuple[AuthSession, str]:

    token = generate_secure_token()
    token_hash = hash_token(token)
    now = time_now()

    expires_at = now + timedelta(
        minutes=get_settings().auth_session_expire_minutes
    )

    new_session = AuthSession(
        account_id=account_id,
        token_hash=token_hash,
        ip_address=ip_address,
        # Truncate to match AuthSession.user_agent (max_length=512).
        user_agent=user_agent[:512] if user_agent is not None else None,
        created_at=now,
        expires_at=expires_at,
    )
    
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return new_session, token
