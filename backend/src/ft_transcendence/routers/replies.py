from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, or_
from sqlmodel import Session, select

from ft_transcendence.database import ADMIN_ROLE_NAME
from ft_transcendence.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.models.comment import Comment
from ft_transcendence.models.profile import Profile
from ft_transcendence.models.reply import (
    PaginatedReplies,
    Reply,
    ReplyAuthorRead,
    ReplyCreate,
    ReplyRead,
)
from ft_transcendence.models.role import Role
from ft_transcendence.routers.accounts import decode_cursor, encode_cursor

# Router for flat (non-nested) replies referencing a specific comment: /comments/{comment_id}/replies
reply_router = APIRouter(
    prefix="/comments/{comment_id}/replies",
    tags=["replies"],
)


def _build_reply_reads(
    db: Session,
    replies: Sequence[Reply],
) -> list[ReplyRead]:
    """Hydrate Reply ORM rows into ReplyRead schemas with author profile info."""
    # Short-circuit on empty lists so we do not issue a `WHERE account_id IN ()` query.
    if not replies:
        return []

    # Collect unique author account IDs and fetch all matching profiles in a single query.
    user_ids = {reply.user_id for reply in replies}
    profiles = db.exec(
        select(Profile).where(Profile.account_id.in_(user_ids))
    ).all()
    # Map account_id -> Profile for O(1) lookup while assembling each ReplyRead.
    profiles_by_account_id = {profile.account_id: profile for profile in profiles}

    results: list[ReplyRead] = []
    for reply in replies:
        profile = profiles_by_account_id.get(reply.user_id)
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


@reply_router.post("", response_model=ReplyRead, status_code=201)
def create_reply(
    comment_id: int,
    reply: ReplyCreate,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("replies.create"))],
) -> ReplyRead:
    """Add a reply to a comment (replies refer to a comment only; no nested replies)."""
    # Behind the scenes, FastAPI has already:
    # 1. Validated and trimmed `reply.content` via ReplyCreate / TrimmedStr (422 if empty/too long).
    # 2. Resolved `current_account` from the session_id cookie (401 if not logged in).
    # 3. Verified the account's role has the "replies.create" permission (403 if not).

    # Verify the target parent comment exists before inserting a reply referencing it.
    comment = db.get(Comment, comment_id)
    if comment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found",
        )

    # Load the current user's profile so we can embed display_name and avatar_url in ReplyRead.
    profile = db.get(Profile, current_account.id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    # Create the Reply row linked directly to `comment_id` and `current_account.id`.
    new_reply = Reply(
        comment_id=comment_id,
        user_id=current_account.id,
        content=reply.content,
    )
    # Persist to PostgreSQL and refresh so the server-generated `id` is populated on `new_reply`.
    db.add(new_reply)
    db.commit()
    db.refresh(new_reply)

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


@reply_router.get("", response_model=PaginatedReplies)
def get_replies(
    comment_id: int,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("replies.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedReplies:
    """Retrieve replies for a comment after cursor, ordered oldest first (thread order)."""
    # Verify the parent comment exists so unknown comment IDs return 404.
    comment = db.get(Comment, comment_id)
    if comment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found",
        )

    # Base query selecting all replies attached to this comment.
    statement = select(Reply).where(Reply.comment_id == comment_id)

    # If a cursor is provided, decode (creation_date, id) and fetch replies strictly after that point.
    if cursor is not None:
        cursor_created_at, cursor_id = decode_cursor(cursor)
        # Because replies are sorted ASC (chronological thread order), "after cursor" means
        # a later timestamp or the same timestamp with a larger ID as a tie-breaker.
        statement = statement.where(
            or_(
                Reply.creation_date > cursor_created_at,
                and_(
                    Reply.creation_date == cursor_created_at,
                    Reply.id > cursor_id,
                ),
            )
        )

    # Sort oldest first so replies read naturally top-to-bottom under the comment.
    statement = statement.order_by(
        Reply.creation_date.asc(),
        Reply.id.asc(),
    )
    # Fetch `limit + 1` rows as a lookahead check to detect whether another page exists.
    replies = db.exec(statement.limit(limit + 1)).all()
    has_next = len(replies) > limit
    replies = replies[:limit]

    # Emit a cursor token only if more replies exist beyond this page.
    next_cursor = None
    if has_next:
        last_reply = replies[-1]
        next_cursor = encode_cursor(last_reply.creation_date, last_reply.id)

    return PaginatedReplies(
        replies=_build_reply_reads(db, replies),
        cursor=next_cursor,
    )


@reply_router.get("/{reply_id}", response_model=ReplyRead)
def get_reply(
    comment_id: int,
    reply_id: int,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("replies.read"))],
) -> ReplyRead:
    """Retrieve a single reply under a comment."""
    # Check that the parent comment exists first.
    comment = db.get(Comment, comment_id)
    if comment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found",
        )

    # Fetch the reply and ensure it belongs to `comment_id` (prevents cross-comment lookup).
    reply = db.get(Reply, reply_id)
    if reply is None or reply.comment_id != comment_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reply not found",
        )

    return _build_reply_reads(db, [reply])[0]


@reply_router.delete("/{reply_id}", status_code=204)
def delete_reply(
    comment_id: int,
    reply_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("replies.delete"))],
) -> None:
    """Delete a reply."""
    # Check that the parent comment exists first.
    comment = db.get(Comment, comment_id)
    if comment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found",
        )

    # Fetch the reply and ensure it belongs to `comment_id`.
    reply = db.get(Reply, reply_id)
    if reply is None or reply.comment_id != comment_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reply not found",
        )

    # Ownership / moderation check: allow deletion only by the reply author or an ADMIN.
    if reply.user_id != current_account.id:
        role = (
            db.get(Role, current_account.role_id)
            if current_account.role_id is not None
            else None
        )
        if role is None or role.name != ADMIN_ROLE_NAME:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot delete another account's reply",
            )

    db.delete(reply)
    db.commit()
