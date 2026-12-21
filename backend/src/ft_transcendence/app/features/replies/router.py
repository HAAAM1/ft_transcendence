from typing import Annotated

from fastapi import APIRouter, Depends, Query

from ft_transcendence.app.core.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.app.features.posts.schema import PaginatedPosts, PostRead
from ft_transcendence.app.features.replies.schema import ReplyCreate
from ft_transcendence.app.features.replies.service import (
    create_reply as create_reply_service,
    delete_reply as delete_reply_service,
    get_reply as get_reply_service,
    list_replies as list_replies_service,
)

reply_router = APIRouter(
    prefix="/comments/{comment_id}/replies",
    tags=["replies"],
)


@reply_router.post("", response_model=PostRead, status_code=201)
def create_reply(
    comment_id: int,
    reply: ReplyCreate,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("replies.create"))],
) -> PostRead:
    """Add a reply to a comment."""
    return create_reply_service(db, comment_id, current_account.id, reply)


@reply_router.get("", response_model=PaginatedPosts)
def get_replies(
    comment_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("replies.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """Retrieve replies for a comment after cursor, ordered oldest first (thread order)."""
    return list_replies_service(db, comment_id, current_account.id, cursor, limit)


@reply_router.get("/{reply_id}", response_model=PostRead)
def get_reply(
    comment_id: int,
    reply_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("replies.read"))],
) -> PostRead:
    """Retrieve a single reply under a comment."""
    return get_reply_service(db, comment_id, reply_id, current_account.id)


@reply_router.delete("/{reply_id}", status_code=204)
def delete_reply(
    comment_id: int,
    reply_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("replies.delete"))],
) -> None:
    """Delete a reply."""
    delete_reply_service(db, comment_id, reply_id, current_account)
