from typing import Annotated

from fastapi import APIRouter, Depends, Query

from ft_transcendence.app.core.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.app.features.likes.schema import PostLikeStatus
from ft_transcendence.app.features.likes.service import (
    get_liked_posts as get_liked_posts_service,
)
from ft_transcendence.app.features.likes.service import (
    like_post as like_post_service,
)
from ft_transcendence.app.features.likes.service import (
    unlike_post as unlike_post_service,
)
from ft_transcendence.app.features.posts.schema import PaginatedPosts

post_like_router = APIRouter(prefix="/posts/{post_id}", tags=["likes"])
liked_posts_router = APIRouter(prefix="/accounts/{account_id}/posts", tags=["likes"])


@post_like_router.post("/likes", response_model=PostLikeStatus, status_code=201)
def like_post(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("post_likes.create"))],
) -> PostLikeStatus:
    return like_post_service(db, post_id, current_account.id)


@post_like_router.delete("/likes", status_code=204)
def unlike_post(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("post_likes.delete"))],
) -> None:
    unlike_post_service(db, post_id, current_account.id)


@liked_posts_router.get("/liked", response_model=PaginatedPosts)
def get_liked_posts(
    account_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    return get_liked_posts_service(db, account_id, current_account.id, cursor, limit)
