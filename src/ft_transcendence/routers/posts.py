from fastapi import APIRouter, Query

from ft_transcendence.models.post import (
    PostCreate,
    PostRead,
    PaginatedPosts,
    PostSearchResult,
)


post_router = APIRouter(prefix="/accounts/{account_id}/posts", tags=["posts"])


@post_router.post("", response_model=PostRead, status_code=201)
def create_post(account_id: str, post: PostCreate) -> PostRead:
    """Create a new post for an account."""
    pass


@post_router.get("", response_model=PaginatedPosts)
def get_posts(account_id: str, cursor: str | None = None) -> PaginatedPosts:
    """Retrieve posts for an account after cursor."""
    pass


@post_router.get("/{post_id}", response_model=PostRead)
def get_post(account_id: str, post_id: str) -> PostRead:
    """Retrieve a single post by ID."""
    pass


@post_router.delete("/{post_id}", status_code=204)
def delete_post(account_id: str, post_id: str) -> None:
    """Delete a post."""
    pass


post_search_router = APIRouter(prefix="/posts", tags=["posts"])


@post_search_router.get("", response_model=PostSearchResult)
def search_posts(
    q: str | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
) -> PostSearchResult:
    """Search posts by content keyword across all accounts."""
    pass
