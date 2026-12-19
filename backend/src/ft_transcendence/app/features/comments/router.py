from typing import Annotated

from fastapi import APIRouter, Depends, Query

from ft_transcendence.app.core.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.app.features.comments.schema import (
    CommentCreate,
    CommentRead,
    PaginatedComments,
)
from ft_transcendence.app.features.comments.service import (
    create_comment as create_comment_service,
    delete_comment as delete_comment_service,
    get_comment as get_comment_service,
    list_comments as list_comments_service,
)

comment_router = APIRouter(
    prefix="/posts/{post_id}/comments",
    tags=["comments"],
)


@comment_router.post("", response_model=CommentRead, status_code=201)
def create_comment(
    post_id: int,
    comment: CommentCreate,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("comments.create"))],
) -> CommentRead:
    """Add a comment to a post."""
    return create_comment_service(db, post_id, current_account.id, comment)


@comment_router.get("", response_model=PaginatedComments)
def get_comments(
    post_id: int,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("comments.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedComments:
    """Retrieve comments for a post after cursor, ordered newest first."""
    return list_comments_service(db, post_id, cursor, limit)


@comment_router.get("/{comment_id}", response_model=CommentRead)
def get_comment(
    post_id: int,
    comment_id: int,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("comments.read"))],
) -> CommentRead:
    """Retrieve a single comment."""
    return get_comment_service(db, post_id, comment_id)


@comment_router.delete("/{comment_id}", status_code=204)
def delete_comment(
    post_id: int,
    comment_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("comments.delete"))],
) -> None:
    """Delete a comment."""
    delete_comment_service(db, post_id, comment_id, current_account)
