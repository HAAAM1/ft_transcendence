from typing import Annotated

from fastapi import APIRouter, Query, Request, Response, status

from ft_transcendence.app.common.rate_limit import limiter
from ft_transcendence.app.core.dependencies import SessionDep
from ft_transcendence.app.features.api_keys.dependencies import APIKeyDep
from ft_transcendence.app.features.posts.schema import PaginatedPosts, PostCreate, PostRead
from ft_transcendence.app.features.posts.service import paginate_posts
from ft_transcendence.app.features.public_api import repository
from ft_transcendence.app.features.public_api.schema import PublicPostReplace
from ft_transcendence.app.features.public_api.service import (
    create_post,
    delete_post,
    get_post,
    replace_post,
)

public_api_router = APIRouter(prefix="/api/v1/posts", tags=["Public API"])


@public_api_router.get("", response_model=PaginatedPosts)
@limiter.shared_limit("60/minute", scope="public-posts")
def list_posts(
    request: Request,
    api_key: APIKeyDep,
    db: SessionDep,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    return paginate_posts(
        db,
        repository.list_posts(api_key.account_id),
        api_key.account_id,
        cursor,
        limit,
    )


@public_api_router.get("/{post_id}", response_model=PostRead)
@limiter.shared_limit("60/minute", scope="public-posts")
def read_post(
    request: Request,
    post_id: int,
    api_key: APIKeyDep,
    db: SessionDep,
) -> PostRead:
    return get_post(db, api_key, post_id)


@public_api_router.post("", response_model=PostRead, status_code=status.HTTP_201_CREATED)
@limiter.shared_limit("60/minute", scope="public-posts")
def create_post_route(
    request: Request,
    payload: PostCreate,
    api_key: APIKeyDep,
    db: SessionDep,
) -> PostRead:
    return create_post(db, api_key, payload)


@public_api_router.put("/{post_id}", response_model=PostRead)
@limiter.shared_limit("60/minute", scope="public-posts")
def replace_post_route(
    request: Request,
    post_id: int,
    payload: PublicPostReplace,
    api_key: APIKeyDep,
    db: SessionDep,
) -> PostRead:
    return replace_post(db, api_key, post_id, payload)


@public_api_router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
@limiter.shared_limit("60/minute", scope="public-posts")
def delete_post_route(
    request: Request,
    post_id: int,
    api_key: APIKeyDep,
    db: SessionDep,
) -> Response:
    delete_post(db, api_key, post_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
