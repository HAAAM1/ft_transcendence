from fastapi import HTTPException, status
from sqlmodel import Session

from ft_transcendence.app.core.security import generate_secure_token, hash_token
from ft_transcendence.app.features.api_keys import repository
from ft_transcendence.app.features.api_keys.model import APIKey
from ft_transcendence.app.features.api_keys.schema import (
    APIKeyCreate,
    APIKeyCreated,
    APIKeyRead,
)

MAX_API_KEYS_PER_ACCOUNT = 10


def create_api_key(
    db: Session,
    account_id: int,
    payload: APIKeyCreate,
) -> APIKeyCreated:
    if repository.get_owned_key_by_name(db, payload.name, account_id) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="API key name already exists",
        )
    if repository.count_owned_keys(db, account_id) >= MAX_API_KEYS_PER_ACCOUNT:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Maximum number of API keys ({MAX_API_KEYS_PER_ACCOUNT}) reached",
        )

    raw_key = generate_secure_token()
    record = repository.save(
        db,
        APIKey(
            name=payload.name,
            key_hash=hash_token(raw_key),
            account_id=account_id,
        ),
    )
    return APIKeyCreated(
        id=record.id,
        name=record.name,
        api_key=raw_key,
        created_at=record.created_at,
    )


def list_api_keys(db: Session, account_id: int) -> list[APIKeyRead]:
    records = repository.list_owned_keys(db, account_id)
    return [
        APIKeyRead(
            id=record.id,
            name=record.name,
            created_at=record.created_at,
        )
        for record in records
    ]


def authenticate_api_key(db: Session, raw_key: str | None) -> APIKey:
    if not raw_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="A valid X-API-Key header is required",
        )

    record = repository.get_by_hash(db, hash_token(raw_key))
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="A valid X-API-Key header is required",
        )
    return record


def revoke_api_key(db: Session, account_id: int, key_id: int) -> None:
    record = repository.get_owned_key(db, key_id, account_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found",
        )
    repository.delete(db, record)


def revoke_api_key_by_name(db: Session, account_id: int, name: str) -> None:
    record = repository.get_owned_key_by_name(db, name, account_id)
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found",
        )
    repository.delete(db, record)
