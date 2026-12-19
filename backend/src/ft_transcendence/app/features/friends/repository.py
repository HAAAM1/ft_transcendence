from sqlmodel import Session, select
from sqlalchemy import or_

from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.friends.model import Friendship


def get_account(db: Session, account_id: int) -> Account | None:
    return db.get(Account, account_id)


def get_between_accounts(
    db: Session,
    first_account_id: int,
    second_account_id: int,
) -> Friendship | None:
    statement = select(Friendship).where(
        or_(
            (Friendship.requester_id == first_account_id)
            & (Friendship.addressee_id == second_account_id),
            (Friendship.requester_id == second_account_id)
            & (Friendship.addressee_id == first_account_id),
        )
    )
    return db.exec(statement).first()


def save_friendship(db: Session, friendship: Friendship) -> Friendship:
    db.add(friendship)
    db.commit()
    db.refresh(friendship)
    return friendship
