from typing import Annotated

from fastapi import APIRouter, Depends, Form, Query

from ft_transcendence.app.core.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.app.features.comments.service import (
    create_comment as create_comment_service,
)
from ft_transcendence.app.features.comments.service import (
    delete_comment as delete_comment_service,
)
from ft_transcendence.app.features.comments.service import (
    get_comment as get_comment_service,
)
from ft_transcendence.app.features.comments.service import (
    list_comments as list_comments_service,
)
from ft_transcendence.app.features.posts.schema import (
    PaginatedPosts,
    PostCreate,
    PostRead,
)

comment_router = APIRouter(
    prefix="/posts/{post_id}/comments",
    tags=["comments"],
)


@comment_router.post("", response_model=PostRead, status_code=201)
def create_comment(
    post_id: int,
    comment: Annotated[PostCreate, Form(media_type="multipart/form-data")],
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("comments.create"))],
) -> PostRead:
    """Add a comment to a post."""
    return create_comment_service(db, post_id, current_account.id, comment)


@comment_router.get("", response_model=PaginatedPosts)
def get_comments(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("comments.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """Retrieve comments for a post after cursor, ordered newest first."""
    return list_comments_service(db, post_id, current_account.id, cursor, limit)


@comment_router.get("/{comment_id}", response_model=PostRead)
def get_comment(
    post_id: int,
    comment_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("comments.read"))],
) -> PostRead:
    """Retrieve a single comment."""
    return get_comment_service(db, post_id, comment_id, current_account.id)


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
