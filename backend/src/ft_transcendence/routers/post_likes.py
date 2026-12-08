from fastapi import APIRouter

from ft_transcendence.models.post_like import PostLikeStatus


post_like_router = APIRouter(prefix="/posts/{post_id}", tags=["likes"])


@post_like_router.post("/likes", response_model=PostLikeStatus, status_code=201)
def like_post(post_id: int) -> PostLikeStatus:
    """Like a post. The liker is the authenticated user."""
    pass


@post_like_router.delete("/likes", status_code=204)
def unlike_post(post_id: int) -> None:
    """Remove a like from a post."""
    pass
