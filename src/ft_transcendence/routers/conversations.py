from fastapi import APIRouter

from ft_transcendence.models.conversation import ConversationRead


router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.get("", response_model=list[ConversationRead])
def get_conversations(limit: int = 20, offset: int = 0) -> list[ConversationRead]:
    """List all conversations for the authenticated account."""
    pass


@router.get("/{conversation_id}", response_model=ConversationRead)
def get_conversation(conversation_id: str) -> ConversationRead:
    """Retrieve a single conversation."""
    pass


@router.delete("/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: str) -> None:
    """Delete a conversation."""
    pass

