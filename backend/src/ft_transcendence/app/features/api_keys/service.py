import hashlib
import secrets

from fastapi import HTTPException, status
from sqlmodel import Session

from ft_transcendence.app.features.api_keys import repository
from ft_transcendence.app.features.api_keys.model import APIKey
from ft_transcendence.app.features.api_keys.schema import APIKeyCreate, APIKeyCreated


def hash_api_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def create_api_key(
    db: Session,
    account_id: int,
    payload: APIKeyCreate,
) -> APIKeyCreated:
    raw_key = secrets.token_urlsafe(32)
    record = repository.save(
        db,
        APIKey(
            name=payload.name.strip(),
            key_hash=hash_api_key(raw_key),
            account_id=account_id,
        ),
    )
    return APIKeyCreated(
        id=record.id,
        name=record.name,
        api_key=raw_key,
        created_at=record.created_at,
    )


def authenticate_api_key(db: Session, raw_key: str | None) -> APIKey:
    if not raw_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="A valid X-API-Key header is required",
        )

    record = repository.get_by_hash(db, hash_api_key(raw_key))
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="A valid X-API-Key header is required",
        )
    return record


def revoke_api_key(db: Session, account_id: int, key_id: int) -> None:
    record = repository.get_owned_key(db, key_id, account_id)
    if record is None:
        raise HTTPException(status_code=404, detail="API key not found")
    repository.delete(db, record)
