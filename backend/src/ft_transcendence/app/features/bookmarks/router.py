from typing import Annotated

from fastapi import APIRouter, Depends, Query

from ft_transcendence.app.core.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.app.features.bookmarks.schema import BookmarkStatus
from ft_transcendence.app.features.bookmarks.service import (
    create_bookmark,
    list_bookmarked_posts,
    remove_bookmark,
)
from ft_transcendence.app.features.posts.schema import PaginatedPosts

post_bookmark_router = APIRouter(prefix="/posts/{post_id}", tags=["bookmarks"])

bookmark_router = APIRouter(prefix="/bookmarks", tags=["bookmarks"])


@post_bookmark_router.post("/bookmarks", response_model=BookmarkStatus, status_code=201)
def bookmark_post(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("bookmarks.create"))],
) -> BookmarkStatus:
    return create_bookmark(db, post_id, current_account.id)


@post_bookmark_router.delete("/bookmarks", status_code=204)
def unbookmark_post(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("bookmarks.delete"))],
) -> None:
    remove_bookmark(db, post_id, current_account.id)


@bookmark_router.get("", response_model=PaginatedPosts)
def get_bookmarked_posts(
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("bookmarks.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    return list_bookmarked_posts(db, current_account.id, cursor, limit)
