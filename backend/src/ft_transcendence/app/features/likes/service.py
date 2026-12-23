from fastapi import HTTPException, status
from sqlmodel import Session, select

from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.likes import repository
from ft_transcendence.app.features.likes.model import PostLike
from ft_transcendence.app.features.likes.schema import PostLikeStatus
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.notifications.service import notify
from ft_transcendence.app.features.profiles.model import Profile
from ft_transcendence.app.features.posts.schema import PaginatedPosts
from ft_transcendence.app.features.posts.service import (
    filter_visible_posts,
    paginate_posts,
    require_post_access,
)


def like_post(db: Session, post_id: int, account_id: int) -> PostLikeStatus:
    post = require_post_access(db, post_id, account_id)
    if repository.get_post_like(db, post_id, account_id) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Post already liked",
        )

    repository.add_like(db, post_id, account_id)
    if post.account_id != account_id:
        actor_profile = db.get(Profile, account_id)
        if actor_profile is not None:
            notify(
                db, post.account_id, "like", actor_profile.display_name,
                "Liked your post.", actor_id=account_id, target_id=post_id,
            )
    return PostLikeStatus(
        post_id=post_id,
        like_count=repository.count_likes(db, post_id),
    )


def unlike_post(db: Session, post_id: int, account_id: int) -> None:
    require_post_access(db, post_id, account_id)
    like = repository.get_post_like(db, post_id, account_id)
    if like is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Like not found",
        )
    repository.delete_like(db, like)


def get_liked_posts(
    db: Session,
    account_id: int,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedPosts:
    if db.get(Account, account_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )
    statement = filter_visible_posts(
        select(Post)
        .join(PostLike, PostLike.post_id == Post.id)
        .where(PostLike.account_id == account_id),
        current_account_id,
    )
    return paginate_posts(db, statement, current_account_id, cursor, limit)
