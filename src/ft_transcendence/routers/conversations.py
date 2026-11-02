from fastapi import APIRouter

from ft_transcendence.models.conversation import (
    ConversationRead,
    PaginatedConversations,
)


conversation_router = APIRouter(prefix="/conversations", tags=["conversations"])


@conversation_router.get("", response_model=PaginatedConversations)
def get_conversations(cursor: str | None = None) -> PaginatedConversations:
    """List conversations for the authenticated account, ordered by recent activity."""
    pass


@conversation_router.get("/{conversation_id}", response_model=ConversationRead)
def get_conversation(conversation_id: str) -> ConversationRead:
    """Retrieve a single conversation."""
    pass


@conversation_router.delete("/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: str) -> None:
    """Delete a conversation."""
    pass
