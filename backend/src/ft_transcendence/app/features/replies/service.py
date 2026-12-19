from collections.abc import Sequence

from fastapi import HTTPException, status
from sqlalchemy import and_, or_
from sqlmodel import Session

from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor
from ft_transcendence.app.core.database import ADMIN_ROLE_NAME
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.replies import repository
from ft_transcendence.app.features.replies.model import Reply
from ft_transcendence.app.features.replies.schema import (
    PaginatedReplies,
    ReplyAuthorRead,
    ReplyCreate,
    ReplyRead,
)


def build_reply_reads(db: Session, replies: Sequence[Reply]) -> list[ReplyRead]:
    if not replies:
        return []

    profiles = repository.get_profiles_by_account_id(
        db,
        {reply.user_id for reply in replies},
    )
    results: list[ReplyRead] = []
    for reply in replies:
        profile = profiles.get(reply.user_id)
        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found",
            )
        results.append(
            ReplyRead(
                id=reply.id,
                comment_id=reply.comment_id,
                content=reply.content,
                creation_date=reply.creation_date,
                author=ReplyAuthorRead(
                    account_id=profile.account_id,
                    display_name=profile.display_name,
                    avatar_url=profile.avatar_url,
                ),
            )
        )
    return results


def _require_comment(db: Session, comment_id: int) -> None:
    if repository.get_comment(db, comment_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found",
        )


def _require_comment_reply(db: Session, comment_id: int, reply_id: int) -> Reply:
    _require_comment(db, comment_id)
    reply = repository.get_reply(db, reply_id)
    if reply is None or reply.comment_id != comment_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reply not found",
        )
    return reply


def create_reply(
    db: Session,
    comment_id: int,
    account_id: int,
    payload: ReplyCreate,
) -> ReplyRead:
    _require_comment(db, comment_id)
    profile = repository.get_profile(db, account_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    new_reply = repository.add_reply(
        db,
        Reply(
            comment_id=comment_id,
            user_id=account_id,
            content=payload.content,
        ),
    )
    return ReplyRead(
        id=new_reply.id,
        comment_id=new_reply.comment_id,
        content=new_reply.content,
        creation_date=new_reply.creation_date,
        author=ReplyAuthorRead(
            account_id=profile.account_id,
            display_name=profile.display_name,
            avatar_url=profile.avatar_url,
        ),
    )


def list_replies(
    db: Session,
    comment_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedReplies:
    _require_comment(db, comment_id)

    cursor_clause = None
    if cursor is not None:
        cursor_created_at, cursor_id = decode_cursor(cursor)
        cursor_clause = or_(
            Reply.creation_date > cursor_created_at,
            and_(
                Reply.creation_date == cursor_created_at,
                Reply.id > cursor_id,
            ),
        )

    replies, has_next = repository.get_replies_page(db, comment_id, cursor_clause, limit)
    next_cursor = None
    if has_next:
        last_reply = replies[-1]
        next_cursor = encode_cursor(last_reply.creation_date, last_reply.id)

    return PaginatedReplies(
        replies=build_reply_reads(db, replies),
        cursor=next_cursor,
    )


def get_reply(db: Session, comment_id: int, reply_id: int) -> ReplyRead:
    reply = _require_comment_reply(db, comment_id, reply_id)
    return build_reply_reads(db, [reply])[0]


def delete_reply(
    db: Session,
    comment_id: int,
    reply_id: int,
    current_account: Account,
) -> None:
    reply = _require_comment_reply(db, comment_id, reply_id)
    if reply.user_id != current_account.id:
        role = (
            repository.get_role(db, current_account.role_id)
            if current_account.role_id is not None
            else None
        )
        if role is None or role.name != ADMIN_ROLE_NAME:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot delete another account's reply",
            )

    repository.delete_reply(db, reply)
