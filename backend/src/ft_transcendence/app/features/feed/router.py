from typing import Annotated

from fastapi import APIRouter, Depends, Query

from ft_transcendence.app.core.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.app.features.feed.schema import PaginatedPosts
from ft_transcendence.app.features.feed.service import (
    get_friends_posts as get_friends_posts_service,
)
from ft_transcendence.app.features.feed.service import (
    get_trending_posts as get_trending_posts_service,
)

feed_router = APIRouter(prefix="/feed", tags=["feed"])


@feed_router.get("/friends", response_model=PaginatedPosts)
def get_friends_posts(
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    return get_friends_posts_service(db, current_account.id, cursor, limit)


@feed_router.get("/trending", response_model=PaginatedPosts)
def get_trending_posts(
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    return get_trending_posts_service(db, current_account.id, cursor, limit)
