from fastapi import APIRouter, Query

from ft_transcendence.models.post import (
    PostCreate,
    PostRead,
    PaginatedPosts,
    PostSearchResult,
)


account_post_router = APIRouter(
    prefix="/accounts/{account_id}/posts",
    tags=["posts"],
)


@account_post_router.post("", response_model=PostRead, status_code=201)
def create_post(account_id: str, post: PostCreate) -> PostRead:
    """Create a new post for an account."""
    pass


@account_post_router.get("", response_model=PaginatedPosts)
def get_posts(
    account_id: str,
    cursor: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
) -> PaginatedPosts:
    """Retrieve posts for an account after cursor."""
    pass


post_router = APIRouter(prefix="/posts", tags=["posts"])


@post_router.get("", response_model=PostSearchResult)
def search_posts(
    q: str,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
) -> PostSearchResult:
    """Search posts by content keyword across all accounts."""
    pass


@post_router.get("/friends", response_model=PaginatedPosts)
def get_friends_posts(
    cursor: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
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
    limit: int = Query(default=20, ge=1, le=100),
) -> PaginatedPosts:
    """List posts liked by the authenticated account.

    Each returned post has ``liked_by_me`` set to true. Results are ordered by
    the post creation date, newest first, and paginated using the returned
    cursor. Posts the account has unliked are excluded.
    """
    pass


@post_router.get("/{post_id}", response_model=PostRead)
def get_post(post_id: str) -> PostRead:
    """Retrieve a single post by ID."""
    pass


@post_router.delete("/{post_id}", status_code=204)
def delete_post(post_id: str) -> None:
    """Delete a post."""
    pass
