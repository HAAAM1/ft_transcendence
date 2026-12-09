from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlmodel import Session, select
from sqlalchemy import and_, or_

from ft_transcendence.utils import time_now
from ft_transcendence.dependencies import get_db
from ft_transcendence.models.account import Account
from ft_transcendence.models.conversation import Conversation
from ft_transcendence.routers.accounts import decode_cursor ,encode_cursor
from ft_transcendence.models.message import Message, MessageCreate, MessageRead, PaginatedMessages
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
def delete_message(
    message_id: int,
    current_account : Account = Depends(get_current_account),
    db : Session = Depends(get_db)
) -> None:
    """Delete a message sent by the authenticated account."""

    statement = select(Message).where(
        and_(
            Message.id == message_id,
            Message.sender_id ==  current_account.id
        )
    )

    message = db.exec(statement).first()

    if message is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )

    db.delete(message)
    db.commit()


message_router = APIRouter(
    prefix="/conversations/{conversation_id}/messages",
    tags=["messages"],
)


@message_router.get("", response_model=PaginatedMessages)
def get_messages(
    conversation_id: int,
    cursor: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    current_account: Account = Depends(get_current_account),
    db: Session = Depends(get_db),
) -> PaginatedMessages:
    """Retrieve message history for a conversation after cursor."""

    statement = select(Conversation).where(
        and_(
            Conversation.id == conversation_id,
            or_(
                Conversation.user1_id == current_account.id,
                Conversation.user2_id == current_account.id
            )
        )
    )

    conversation = db.exec(statement).first()
    if conversation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    statement = select(Message).where(
        Message.conversation_id == conversation_id 
    )

    if cursor is not None:
        cursor_created_at , cursor_id = decode_cursor(cursor)
        statement = statement.where(
            or_(
                Message.created_at > cursor_created_at,
                and_(
                    Message.created_at == cursor_created_at,
                    Message.id > cursor_id
                )
            )
        )

    statement = statement.order_by(
        Message.created_at,
        Message.id
    )

    messages = db.exec(statement.limit(limit + 1)).all()
    has_next = len(messages) > limit
    messages = messages[:limit]
    next_cursor = None

    if has_next:
        last_message = messages[-1]

        next_cursor = encode_cursor(
            last_message.created_at, 
            last_message.id
        )

    return PaginatedMessages(
        messages=messages,
        next_cursor=next_cursor
    )


    