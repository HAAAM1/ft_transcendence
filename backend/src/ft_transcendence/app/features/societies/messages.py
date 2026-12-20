from collections.abc import Sequence

from fastapi import HTTPException, status
from sqlmodel import Session

from ft_transcendence.app.features.societies import repository
from ft_transcendence.app.features.societies.common import (
    build_cursor_clause,
    encode_next_cursor,
    require_membership,
    require_society,
)
from ft_transcendence.app.features.societies.model import SocietyMessage, SocietyRole
from ft_transcendence.app.features.societies.schema import (
    PaginatedSocietyMessages,
    SocietyMemberAccountRead,
    SocietyMessageCreate,
    SocietyMessageRead,
)


def build_message_reads(
    db: Session,
    messages: Sequence[SocietyMessage],
) -> list[SocietyMessageRead]:
    if not messages:
        return []

    profiles = repository.get_profiles_by_account_id(
        db,
        {message.sender_id for message in messages},
    )
    results: list[SocietyMessageRead] = []
    for message in messages:
        profile = profiles.get(message.sender_id)
        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found",
            )
        results.append(
            SocietyMessageRead(
                id=message.id,
                society_id=message.society_id,
                content=message.content,
                created_at=message.created_at,
                sender=SocietyMemberAccountRead(
                    account_id=profile.account_id,
                    display_name=profile.display_name,
                    avatar_url=profile.avatar_url,
                ),
            )
        )
    return results


def send_chat_message(
    db: Session,
    society_id: int,
    current_account_id: int,
    payload: SocietyMessageCreate,
) -> SocietyMessageRead:
    require_society(db, society_id)
    require_membership(db, society_id, current_account_id)

    message = repository.save_message(
        db,
        SocietyMessage(
            society_id=society_id,
            sender_id=current_account_id,
            content=payload.content,
        ),
    )
    return build_message_reads(db, [message])[0]


def list_chat_messages(
    db: Session,
    society_id: int,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedSocietyMessages:
    require_society(db, society_id)
    require_membership(db, society_id, current_account_id)

    cursor_clause = build_cursor_clause(
        cursor,
        SocietyMessage.created_at,
        SocietyMessage.id,
    )
    messages, has_next = repository.get_messages_page(db, society_id, cursor_clause, limit)
    return PaginatedSocietyMessages(
        messages=build_message_reads(db, messages),
        cursor=encode_next_cursor(messages, has_next, "created_at"),
    )


def delete_chat_message(
    db: Session,
    society_id: int,
    message_id: int,
    current_account_id: int,
) -> None:
    require_society(db, society_id)
    member = require_membership(db, society_id, current_account_id)

    message = repository.get_message(db, society_id, message_id)
    if message is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found",
        )
    if message.sender_id != current_account_id and member.role not in {
        SocietyRole.owner,
        SocietyRole.moderator,
    }:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot delete another member's message",
        )

    repository.delete_message(db, message)
