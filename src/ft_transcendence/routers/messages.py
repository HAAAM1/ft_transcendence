from fastapi import APIRouter

from ft_transcendence.models.message import MessageRead


router = APIRouter(
    prefix="/conversations/{conversation_id}/messages",
    tags=["messages"],
)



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




