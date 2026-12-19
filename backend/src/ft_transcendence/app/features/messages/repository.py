from sqlalchemy import and_
from sqlmodel import Session, select

from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.messages.model import Conversation
from ft_transcendence.app.features.messages.model import Message


def get_account(db: Session, account_id: int) -> Account | None:
    return db.get(Account, account_id)


def get_conversation(
    db: Session,
    user1_id: int,
    user2_id: int,
) -> Conversation | None:
    statement = select(Conversation).where(
        and_(
            Conversation.user1_id == user1_id,
            Conversation.user2_id == user2_id,
        )
    )
    return db.exec(statement).first()


def add_conversation(db: Session, conversation: Conversation) -> None:
    db.add(conversation)
    db.flush()


def save_message(db: Session, message: Message) -> Message:
    db.add(message)
    db.commit()
    db.refresh(message)
    return message
