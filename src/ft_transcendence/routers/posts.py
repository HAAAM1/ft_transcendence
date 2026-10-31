from fastapi import APIRouter

from ft_transcendence.models.post import PostCreate, PostRead


router = APIRouter(prefix="/accounts/{account_id}/posts", tags=["posts"])


@router.post("", response_model=PostRead, status_code=201)
def create_post(account_id: str, post: PostCreate) -> PostRead:
    """Create a new post for an account."""
    pass


@router.get("", response_model=list[PostRead])
def get_posts(account_id: str, limit: int = 20, offset: int = 0) -> list[PostRead]:
    """Retrieve all posts for an account."""
    pass


@router.get("/{post_id}", response_model=PostRead)
def get_post(account_id: str, post_id: str) -> PostRead:
    """Retrieve a single post by ID."""
    pass


@router.delete("/{post_id}", status_code=204)
def delete_post(account_id: str, post_id: str) -> None:
    """Delete a post."""
    pass
