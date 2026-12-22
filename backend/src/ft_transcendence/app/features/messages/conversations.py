from datetime import UTC
from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import and_, or_
from sqlmodel import select

from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor
from ft_transcendence.app.core.dependencies import CurrentAccountDep, SessionDep
from ft_transcendence.app.features.messages.model import Conversation
from ft_transcendence.app.features.messages.schema import (
    ConversationRead,
    PaginatedConversations,
)
from ft_transcendence.app.features.profiles.model import Profile

conversation_router = APIRouter(prefix="/conversations", tags=["conversations"])


def _conversations_with_profiles(account_id: int):
    return select(Conversation, Profile).join(
        Profile,
        and_(
            Profile.account_id.in_([Conversation.user1_id, Conversation.user2_id]),
            Profile.account_id != account_id,
        ),
    )


@conversation_router.get("", response_model=PaginatedConversations)
def get_conversations(
    db: SessionDep,
    current_account: CurrentAccountDep,
    cursor: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
) -> PaginatedConversations:
    """List conversations for the authenticated account, ordered by recent activity."""
    statement = _conversations_with_profiles(current_account.id).where(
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
        last_conversation, _ = conversations[-1]

        next_cursor = encode_cursor(
            last_conversation.updated_at.replace(tzinfo=UTC),
            last_conversation.id,
        )

    return PaginatedConversations(
        conversations=[
            ConversationRead.model_validate(conversation, update={"profile": profile})
            for conversation, profile in conversations
        ],
        cursor=next_cursor,
    )


@conversation_router.get("/{conversation_id}", response_model=ConversationRead)
def get_conversation(
    db: SessionDep,
    current_account: CurrentAccountDep,
    conversation_id: int,
) -> ConversationRead:
    """Retrieve a single conversation."""
    statement = _conversations_with_profiles(current_account.id).where(
        and_(
            Conversation.id == conversation_id,
            or_(
                Conversation.user1_id == current_account.id,
                Conversation.user2_id == current_account.id,
            ),
        )
    )
    row = db.exec(statement).first()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )

    conversation, profile = row
    return ConversationRead.model_validate(conversation, update={"profile": profile})
