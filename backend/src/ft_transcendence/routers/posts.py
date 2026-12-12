from typing import Annotated

from fastapi import APIRouter, Query

from ft_transcendence.models.post import (
    PaginatedPosts,
    PostCreate,
    PostRead,
    PostSearchResult,
)
from ft_transcendence.types import TrimmedStr

account_post_router = APIRouter(
    prefix="/accounts/{account_id}/posts",
    tags=["posts"],
)


@account_post_router.post("", response_model=PostRead, status_code=201)
def create_post(account_id: int, post: PostCreate) -> PostRead:
    """Create a new post for an account."""
    pass


@account_post_router.get("", response_model=PaginatedPosts)
def get_posts(
    account_id: int,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """Retrieve posts for an account after cursor."""
    pass


post_router = APIRouter(prefix="/posts", tags=["posts"])


@post_router.get("", response_model=PostSearchResult)
def search_posts(
    q: TrimmedStr,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PostSearchResult:
    """Search posts by content keyword across all accounts."""
    pass


@post_router.get("/friends", response_model=PaginatedPosts)
def get_friends_posts(
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """List posts created by accepted friends of the authenticated account.

    Friendships are considered in either direction. Pending requests and posts
    from unrelated accounts are excluded. Results are ordered newest first and
    paginated using the returned cursor.
    """
    pass


@post_router.get("/liked", response_model=PaginatedPosts)
def get_liked_posts(
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """List posts liked by the authenticated account.

    Each returned post has ``liked_by_me`` set to true. Results are ordered by
    the post creation date, newest first, and paginated using the returned
    cursor. Posts the account has unliked are excluded.
    """
    pass


@post_router.get("/{post_id}", response_model=PostRead)
def get_post(post_id: int) -> PostRead:
    """Retrieve a single post by ID."""
    pass


@post_router.delete("/{post_id}", status_code=204)
def delete_post(post_id: int) -> None:
    """Delete a post."""
    pass
