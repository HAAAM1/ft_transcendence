from fastapi import APIRouter

from ft_transcendence.models.comment import (
    CommentCreate,
    CommentRead,
    PaginatedComments,
)


comment_router = APIRouter(
    prefix="/posts/{post_id}/comments",
    tags=["comments"],
)


@comment_router.post("", response_model=CommentRead, status_code=201)
def create_comment(post_id: str, comment: CommentCreate) -> CommentRead:
    """Add a comment to a post."""
    pass


@comment_router.get("", response_model=PaginatedComments)
def get_comments(post_id: str, cursor: str | None = None) -> PaginatedComments:
    """Retrieve comments for a post after cursor."""
    pass


@comment_router.get("/{comment_id}", response_model=CommentRead)
def get_comment(post_id: str, comment_id: str) -> CommentRead:
    """Retrieve a single comment."""
    pass


@comment_router.delete("/{comment_id}", status_code=204)
def delete_comment(post_id: str, comment_id: str) -> None:
    """Delete a comment."""
    pass
