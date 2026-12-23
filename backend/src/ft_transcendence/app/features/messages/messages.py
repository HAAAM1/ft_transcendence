from datetime import UTC

from fastapi import APIRouter, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import and_, or_, tuple_
from sqlmodel import select

from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor
from ft_transcendence.app.core.dependencies import (
    CurrentAccountDep,
    SessionDep,
)
from ft_transcendence.app.features.messages.model import Conversation, Message
from ft_transcendence.app.features.messages.schema import (
    MessageCreate,
    MessageRead,
    PaginatedMessages,
)
from ft_transcendence.app.features.messages.service import (
    send_message as send_message_service,
)
from ft_transcendence.app.features.uploads.service import AUDIO_DIR

# Direct message router — no conversation_id required.
# Creates the conversation automatically on first message.
direct_router = APIRouter(prefix="/messages", tags=["messages"])


@direct_router.post("", response_model=MessageRead, status_code=201)
def send_message(
    message: MessageCreate,
    current_account: CurrentAccountDep,
    db: SessionDep,
) -> MessageRead:
    """Send a direct message to a user.

    If no conversation exists between the authenticated user and the
    recipient, one is created automatically before the message is stored.
    The conversation's updated_at timestamp is refreshed.
    """
    return send_message_service(db, current_account.id, message)


@direct_router.post("/audio", response_model=MessageRead, status_code=201)
def send_audio_message(
    current_account: CurrentAccountDep,
    db: SessionDep,
    audio: UploadFile,
    recipient_id: int = Form(),
) -> Message:
    message = MessageCreate(recipient_id=recipient_id, content="Voice message")
    return send_message_service(db, current_account.id, message, audio)


@direct_router.get("/{message_id}/audio", response_class=FileResponse)
def get_message_audio(
    message_id: int, current_account: CurrentAccountDep, db: SessionDep
) -> FileResponse:
    message = db.exec(
        select(Message).join(Conversation).where(
            Message.id == message_id,
            or_(
                Conversation.user1_id == current_account.id,
                Conversation.user2_id == current_account.id,
            ),
        )
    ).first()
    if not message or not message.audio:
        raise HTTPException(404, "Audio not found")
    path = AUDIO_DIR / message.audio.filename
    if not path.is_file():
        raise HTTPException(404, "Audio not found")
    return FileResponse(
        path,
        media_type=f"audio/{path.suffix[1:]}",
        headers={"Cache-Control": "private, no-store"},
    )


@direct_router.delete("/{message_id}", status_code=204)
def delete_message(
    message_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
) -> None:
    """Delete a message sent by the authenticated account."""

    message = db.get(Message, message_id)
    if not message or message.sender_id != current_account.id:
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
    current_account: CurrentAccountDep,
    db: SessionDep,
    cursor: str | None = None,
    newest_first: bool = False,
    limit: int = Query(default=50, ge=1, le=100),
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


    
