from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlmodel import Session, select
from sqlalchemy import and_, or_

from ft_transcendence.utils import time_now
from ft_transcendence.dependencies import get_db
from ft_transcendence.models.account import Account
from ft_transcendence.models.conversation import Conversation
from ft_transcendence.models.message import Message, MessageCreate, MessageRead
from ft_transcendence.dependencies import get_current_account

# Direct message router — no conversation_id required.
# Creates the conversation automatically on first message.
direct_router = APIRouter(prefix="/messages", tags=["messages"])


@direct_router.post("", response_model=MessageRead, status_code=201)
def send_message(
    message: MessageCreate,
    current_account: Account = Depends(get_current_account),
    db: Session = Depends(get_db),
) -> MessageRead:
    """Send a direct message to a user.

    If no conversation exists between the authenticated user and the
    recipient, one is created automatically before the message is stored.
    The conversation's updated_at timestamp is refreshed.
    """
    recipient = db.get(Account, message.recipient_id)

    if recipient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipient not found",
        )

    if message.recipient_id == current_account.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot send a message to yourself",
        )
    user1_id = min(current_account.id, recipient.id)
    user2_id = max(current_account.id, recipient.id)

    statement = select(Conversation).where(
        and_(
            Conversation.user1_id == user1_id,
            Conversation.user2_id == user2_id,
        )
    )
    conversation = db.exec(statement).first()

    if conversation is None:
        conversation = Conversation(
            user1_id=user1_id,
            user2_id=user2_id
        )
        db.add(conversation)
        db.flush()

    new_message = Message(
        conversation_id = conversation.id,
        sender_id = current_account.id,
        content=message.content
    )
    conversation.updated_at = time_now()

    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    return new_message



@direct_router.delete("/{message_id}", status_code=204)
def delete_message(message_id: int) -> None:
    """Delete a message sent by the authenticated account."""
    pass


message_router = APIRouter(
    prefix="/conversations/{conversation_id}/messages",
    tags=["messages"],
)


# @message_router.get("", response_model=PaginatedMessages)
# def get_messages(
#     conversation_id: int,
#     cursor: str | None = None,
#     limit: Annotated[int, Query(ge=1, le=100)] = 50,
# ) -> PaginatedMessages:
#     """Retrieve message history for a conversation after cursor."""
#     pass
