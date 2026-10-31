from fastapi import APIRouter

from ft_transcendence.models.message import DirectMessageCreate, MessageCreate, MessageRead


# Direct message router — no conversation_id required.
# Creates the conversation automatically on first message.
direct_router = APIRouter(prefix="/messages", tags=["messages"])


@direct_router.post("", response_model=MessageRead, status_code=201)
def send_direct_message(message: DirectMessageCreate) -> MessageRead:
    """Send a direct message to a user.

    If no conversation exists between the authenticated user and the
    recipient, one is created automatically before the message is stored.
    """
    pass


router = APIRouter(
    prefix="/conversations/{conversation_id}/messages",
    tags=["messages"],
)



@router.post("", response_model=MessageRead, status_code=201)
def create_message(conversation_id: str, message: MessageCreate) -> MessageRead:
    """Send a new message in a conversation."""
    pass


@router.get("", response_model=list[MessageRead])
def get_messages(
    conversation_id: str, limit: int = 50, offset: int = 0
) -> list[MessageRead]:
    """Retrieve message history for a conversation."""
    pass


@router.get("/{message_id}", response_model=MessageRead)
def get_message(
    conversation_id: str, message_id: str
) -> MessageRead:
    """Retrieve a single message."""
    pass


@router.delete("/{message_id}", status_code=204)
def delete_message(conversation_id: str, message_id: str) -> None:
    """Delete a message."""
    pass




