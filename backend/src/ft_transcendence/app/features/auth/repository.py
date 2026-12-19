from sqlmodel import Session, select

from ft_transcendence.app.features.accounts.model import Account


def get_account_by_email(db: Session, email: str) -> Account | None:
    return db.exec(select(Account).where(Account.email == email)).first()
