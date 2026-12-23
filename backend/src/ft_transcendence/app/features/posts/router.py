from typing import Annotated

from fastapi import APIRouter, Depends, Form, Query
from fastapi.responses import FileResponse

from ft_transcendence.app.common.types import TrimmedStr
from ft_transcendence.app.core.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.app.features.posts import service
from ft_transcendence.app.features.posts.schema import (
    PaginatedPosts,
    PostCreate,
    PostRead,
)

account_post_router = APIRouter(
    prefix="/accounts/{account_id}/posts",
    tags=["posts"],
)


@account_post_router.post("", response_model=PostRead, status_code=201)
def create_post(
    account_id: int,
    post: Annotated[PostCreate, Form(media_type="multipart/form-data")],
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.create"))],
) -> PostRead:
    """Create a new post for an account."""
    return service.create_account_post(db, account_id, current_account.id, post)


@account_post_router.get("", response_model=PaginatedPosts)
def get_posts(
    account_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """Retrieve posts for an account after cursor."""
    return service.list_account_posts(db, account_id, current_account.id, cursor, limit)


@account_post_router.get("/comments", response_model=PaginatedPosts)
def get_account_comments(
    account_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("comments.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """List comments written by this account, newest first."""
    return service.list_account_comments(db, account_id, current_account.id, cursor, limit)



post_router = APIRouter(prefix="/posts", tags=["posts"])


@post_router.get("", response_model=PaginatedPosts)
def search_posts(
    q: Annotated[TrimmedStr, Query(min_length=1)],
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """Search posts by content keyword across all accounts."""
    return service.search_posts(db, q, current_account.id, cursor, limit)


@post_router.get("/{post_id}", response_model=PostRead)
def get_post(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.read"))],
) -> PostRead:
    """Retrieve a single post by ID."""
    return service.get_post_detail(db, post_id, current_account.id)


@post_router.delete("/{post_id}", status_code=204)
def delete_post(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.delete"))],
) -> None:
    """Delete a post."""
    service.delete_post_by_id(db, post_id, current_account)


@post_router.get("/{post_id}/attachement", response_class=FileResponse)
def stream_post_attachment(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.read"))],
) -> FileResponse:
    """Stream the uploaded file attached to a visible post."""
    path = service.get_post_attachment_path(db, post_id, current_account.id)
    return FileResponse(path, headers={"Cache-Control": "private, no-store"})
