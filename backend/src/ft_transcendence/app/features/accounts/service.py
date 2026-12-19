from sqlmodel import Session

from ft_transcendence.app.features.accounts import repository
from ft_transcendence.app.core.security import hash_password
from ft_transcendence.app.core.exceptions import http_error
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.accounts.schema import AccountCreate
from ft_transcendence.app.features.profiles.model import Profile


def register_account(db: Session, payload: AccountCreate) -> Account:
    if repository.get_account_by_email(db, payload.email) is not None:
        raise http_error(status_code=409, detail="Email already registered")

    account = Account(
        email=payload.email,
        password_hash=hash_password(payload.password),
        role=repository.get_user_role(db),
        profile=Profile(display_name=payload.display_name),
    )
    return repository.save_account(db, account)
