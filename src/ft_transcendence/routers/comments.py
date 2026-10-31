from fastapi import APIRouter

from ft_transcendence.models.comment import CommentCreate, CommentRead


router = APIRouter(
    prefix="/posts/{post_id}/comments",
    tags=["comments"],
)


@router.post("", response_model=CommentRead, status_code=201)
def create_comment(post_id: str, comment: CommentCreate) -> CommentRead:
    """Add a comment to a post."""
    pass


@router.get("", response_model=list[CommentRead])
def get_comments(post_id: str, limit: int = 50, offset: int = 0) -> list[CommentRead]:
    """Retrieve all comments for a post."""
    pass


@router.get("/{comment_id}", response_model=CommentRead)
def get_comment(post_id: str, comment_id: str) -> CommentRead:
    """Retrieve a single comment."""
    pass


@router.delete("/{comment_id}", status_code=204)
def delete_comment(post_id: str, comment_id: str) -> None:
    """Delete a comment."""
    pass
