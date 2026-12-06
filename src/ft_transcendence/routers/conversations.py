from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import and_, or_
from sqlmodel import Session, select

from ft_transcendence.database import get_db
from ft_transcendence.models.account import Account
from ft_transcendence.models.conversation import (
    Conversation,
    ConversationRead,
    PaginatedConversations,
)
from ft_transcendence.utils.security import get_current_account
from ft_transcendence.routers.accounts import decode_cursor , encode_cursor
conversation_router = APIRouter(prefix="/conversations", tags=["conversations"])


@conversation_router.get("", response_model=PaginatedConversations)
def get_conversations(
    cursor: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    current_account: Account = Depends(get_current_account),
    db: Session = Depends(get_db),
) -> PaginatedConversations:
    """List conversations for the authenticated account, ordered by recent activity."""
    statement = select(Conversation).where(
        or_(
            Conversation.user1_id == current_account.id,
            Conversation.user2_id == current_account.id,
        )
    )
    if cursor is not None:
        cursor_updated_at, cursor_id = decode_cursor(cursor)
        statement = statement.where(
            or_(
                Conversation.updated_at < cursor_updated_at,
                and_(
                    Conversation.updated_at == cursor_updated_at,
                    Conversation.id < cursor_id,
                ),
            )
        )
    statement = statement.order_by(
        Conversation.updated_at.desc(),
        Conversation.id.desc(),
    )
    conversations = db.exec(statement.limit(limit + 1)).all()
    has_next = len(conversations) > limit
    conversations = conversations[:limit]
    next_cursor = None

    if has_next:
        last_conversation = conversations[-1]

        next_cursor = encode_cursor(
            last_conversation.updated_at,
            last_conversation.id,
        )

    return PaginatedConversations(
        conversations=conversations,
        next_cursor=next_cursor
    )   


@conversation_router.get("/{conversation_id}", response_model=ConversationRead)
def get_conversation(
    conversation_id: int,
    current_account: Account = Depends(get_current_account),
    db: Session = Depends(get_db),
) -> ConversationRead:
    """Retrieve a single conversation."""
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
            detail="Conversation not found",
        )
    
    return conversation



@conversation_router.delete("/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: int) -> None:
    """Delete a conversation."""
