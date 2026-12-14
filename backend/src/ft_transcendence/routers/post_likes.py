from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlmodel import select

from ft_transcendence.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.models.post import Post
from ft_transcendence.models.post_like import PostLike, PostLikeStatus

# Router for like/unlike endpoints nested under a post: /posts/{post_id}/likes
post_like_router = APIRouter(prefix="/posts/{post_id}", tags=["likes"])


@post_like_router.post("/likes", response_model=PostLikeStatus, status_code=201)
def like_post(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("post_likes.create"))],
) -> PostLikeStatus:
    """Like a post. The liker is the authenticated user."""
    # Behind the scenes, FastAPI has already verified the user's session cookie (`current_account`)
    # and confirmed their role grants the "post_likes.create" permission.

    # Ensure the target post exists before trying to attach a like to it.
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    # Check whether this user already liked this post so we return a clean 409 Conflict
    # instead of hitting a PostgreSQL UniqueConstraint IntegrityError (500).
    existing_like = db.exec(
        select(PostLike).where(
            PostLike.post_id == post_id,
            PostLike.account_id == current_account.id,
        )
    ).first()
    if existing_like is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Post already liked",
        )

    # Insert the PostLike row linking `post_id` and `current_account.id`, then commit.
    new_like = PostLike(
        post_id=post_id,
        account_id=current_account.id,
    )
    db.add(new_like)
    db.commit()

    # Recompute the post's total like count after committing so the response reflects exact DB state.
    like_count = db.exec(
        select(func.count(PostLike.id)).where(PostLike.post_id == post_id)
    ).one()

    return PostLikeStatus(post_id=post_id, like_count=like_count)


@post_like_router.delete("/likes", status_code=204)
def unlike_post(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("post_likes.delete"))],
) -> None:
    """Remove a like from a post."""
    # Ensure the target post exists so unknown post IDs return a clear 404.
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    # Look up the like row belonging to the current user for this post.
    existing_like = db.exec(
        select(PostLike).where(
            PostLike.post_id == post_id,
            PostLike.account_id == current_account.id,
        )
    ).first()
    if existing_like is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Like not found",
        )

    # Delete the PostLike row and commit so the post is no longer liked by this user.
    db.delete(existing_like)
    db.commit()
