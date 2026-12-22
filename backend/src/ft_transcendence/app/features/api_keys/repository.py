from sqlmodel import Session, select

from ft_transcendence.app.features.api_keys.model import APIKey


def get_by_hash(db: Session, key_hash: str) -> APIKey | None:
    return db.exec(select(APIKey).where(APIKey.key_hash == key_hash)).first()


def get_owned_key(db: Session, key_id: int, account_id: int) -> APIKey | None:
    return db.exec(
        select(APIKey).where(
            APIKey.id == key_id,
            APIKey.account_id == account_id,
        )
    ).first()


def list_owned_keys(db: Session, account_id: int) -> list[APIKey]:
    return list(db.exec(
        select(APIKey)
        .where(APIKey.account_id == account_id)
        .order_by(APIKey.created_at.desc())
    ).all())


def save(db: Session, api_key: APIKey) -> APIKey:
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    return api_key


def delete(db: Session, api_key: APIKey) -> None:
    db.delete(api_key)
    db.commit()
