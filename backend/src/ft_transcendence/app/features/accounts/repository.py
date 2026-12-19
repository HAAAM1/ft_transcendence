from sqlmodel import Session, select

from ft_transcendence.app.core.database import USER_ROLE_NAME
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.authorization.model import Role


def get_account_by_email(db: Session, email: str) -> Account | None:
    return db.exec(select(Account).where(Account.email == email)).first()


def get_user_role(db: Session) -> Role:
    return db.exec(select(Role).where(Role.name == USER_ROLE_NAME)).one()


def save_account(db: Session, account: Account) -> Account:
    db.add(account)
    db.commit()
    db.refresh(account)
    return account
