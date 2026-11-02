from fastapi import APIRouter

from ft_transcendence.models.post_like import LikeStatus


post_like_router = APIRouter(prefix="/posts/{post_id}", tags=["likes"])


@post_like_router.post("/likes", response_model=LikeStatus, status_code=201)
def like_post(post_id: str) -> LikeStatus:
    """Like a post. The liker is the authenticated user."""
    pass


@post_like_router.delete("/likes", status_code=204)
def unlike_post(post_id: str) -> None:
    """Remove a like from a post."""
    pass


@post_like_router.get("/likes", response_model=LikeStatus)
def get_likes(post_id: str) -> LikeStatus:
    """Get the like count for a post."""
    pass
