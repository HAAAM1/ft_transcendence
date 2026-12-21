from sqlmodel import Session, select

from ft_transcendence.app.features.posts.model import Post, PostDepth


def list_posts(account_id: int):
    return select(Post).where(Post.account_id == account_id, Post.depth == PostDepth.POST)


def get_post(db: Session, post_id: int, account_id: int) -> Post | None:
    return db.exec(
        select(Post).where(Post.id == post_id, Post.account_id == account_id)
    ).first()


def save(db: Session, post: Post) -> Post:
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


def delete(db: Session, post: Post) -> None:
    db.delete(post)
    db.commit()
