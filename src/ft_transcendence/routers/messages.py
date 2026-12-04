from typing import Annotated

from fastapi import APIRouter, Query

from ft_transcendence.models.message import (
    MessageCreate,
    MessageRead,
    PaginatedMessages,
)

# Direct message router — no conversation_id required.
# Creates the conversation automatically on first message.
direct_router = APIRouter(prefix="/messages", tags=["messages"])


@direct_router.post("", response_model=MessageRead, status_code=201)
def send_message(message: MessageCreate) -> MessageRead:
    """Send a direct message to a user.

    If no conversation exists between the authenticated user and the
    recipient, one is created automatically before the message is stored.
    The conversation's updated_at timestamp is refreshed.
    """
    pass


@direct_router.delete("/{message_id}", status_code=204)
def delete_message(message_id: str) -> None:
    """Delete a message sent by the authenticated account."""
    pass


message_router = APIRouter(
    prefix="/conversations/{conversation_id}/messages",
    tags=["messages"],
)


@message_router.get("", response_model=PaginatedMessages)
def get_messages(
    conversation_id: str,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> PaginatedMessages:
    """Retrieve message history for a conversation after cursor."""
    pass
