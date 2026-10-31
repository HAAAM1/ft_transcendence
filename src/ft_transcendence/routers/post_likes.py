from fastapi import APIRouter

from sqlmodel import SQLModel


class LikeStatus(SQLModel):
    post_id: str
    likes_count: int


router = APIRouter(prefix="/posts/{post_id}", tags=["likes"])


@router.post("/likes", response_model=LikeStatus, status_code=201)
def like_post(post_id: str) -> LikeStatus:
    """Like a post. The liker is the authenticated user."""
    pass


@router.delete("/likes", status_code=204)
def unlike_post(post_id: str) -> None:
    """Remove a like from a post."""
    pass


@router.get("/likes", response_model=LikeStatus)
def get_likes(post_id: str) -> LikeStatus:
    """Get the like count for a post."""
    pass
