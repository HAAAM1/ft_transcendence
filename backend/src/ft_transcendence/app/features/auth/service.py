from fastapi import Request
from sqlmodel import Session

from ft_transcendence.app.features.auth import repository
from ft_transcendence.app.core.security import create_session, verify_password
from ft_transcendence.app.core.exceptions import http_error
from ft_transcendence.app.features.auth.model import AuthSession
from ft_transcendence.app.features.auth.schema import SessionCreate


def authenticate(
    db: Session,
    credentials: SessionCreate,
    request: Request,
) -> tuple[AuthSession, str]:
    account = repository.get_account_by_email(db, credentials.email)
    if account is None or not verify_password(
        credentials.password,
        account.password_hash,
    ):
        raise http_error(status_code=401, detail="Invalid email or password")

    return create_session(
        account_id=account.id,
        db=db,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
