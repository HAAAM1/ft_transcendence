from datetime import UTC
from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlmodel import Session, select, delete
from sqlalchemy import and_, or_, tuple_


from ft_transcendence.app.core.dependencies import get_db , CurrentAccountDep
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.messages.model import Conversation
from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor
from ft_transcendence.app.features.messages.model import Message
from ft_transcendence.app.features.messages.schema import MessageCreate, MessageRead, PaginatedMessages
from ft_transcendence.app.core.dependencies import get_current_account
from ft_transcendence.app.features.messages.service import send_message as send_message_service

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
    return send_message_service(db, current_account.id, message)



@direct_router.delete("/{message_id}", status_code=204)
def delete_message(
    message_id: int,
    current_account : CurrentAccountDep,
    db : Session = Depends(get_db)
) -> None:
    """Delete a message sent by the authenticated account."""

    statement = delete(Message).where(
        Message.id == message_id,
        Message.sender_id == current_account.id
    )

    result = db.exec(statement)
    if result.rowcount == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )

    db.commit()


message_router = APIRouter(
    prefix="/conversations/{conversation_id}/messages",
    tags=["messages"],
)


@message_router.get("", response_model=PaginatedMessages)
def get_messages(
    conversation_id: int,
    cursor: str | None = None,
    newest_first: bool = False,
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
        created_at, message_id = decode_cursor(cursor)
        position = tuple_(Message.created_at, Message.id)
        if newest_first:
            statement = statement.where(position < (created_at, message_id))
        else:
            statement = statement.where(position > (created_at, message_id))

    if newest_first:
        statement = statement.order_by(Message.created_at.desc(), Message.id.desc())
    else:
        statement = statement.order_by(Message.created_at, Message.id)

    messages = db.exec(statement.limit(limit + 1)).all()
    has_next = len(messages) > limit
    messages = messages[:limit]
    next_cursor = None

    if has_next:
        last_message = messages[-1]

        next_cursor = encode_cursor(
            last_message.created_at.replace(tzinfo=UTC),
            last_message.id
        )

    return PaginatedMessages(
        messages=messages,
        next_cursor=next_cursor
    )


    
