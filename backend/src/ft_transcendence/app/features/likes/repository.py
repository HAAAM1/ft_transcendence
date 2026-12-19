from sqlalchemy import func
from sqlmodel import Session, select

from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.likes.model import PostLike


def get_post(db: Session, post_id: int) -> Post | None:
    return db.get(Post, post_id)


def get_post_like(db: Session, post_id: int, account_id: int) -> PostLike | None:
    return db.exec(
        select(PostLike).where(
            PostLike.post_id == post_id,
            PostLike.account_id == account_id,
        )
    ).first()


def add_like(db: Session, post_id: int, account_id: int) -> None:
    db.add(PostLike(post_id=post_id, account_id=account_id))
    db.commit()


def count_likes(db: Session, post_id: int) -> int:
    return db.exec(
        select(func.count(PostLike.id)).where(PostLike.post_id == post_id)
    ).one()


def delete_like(db: Session, like: PostLike) -> None:
    db.delete(like)
    db.commit()
