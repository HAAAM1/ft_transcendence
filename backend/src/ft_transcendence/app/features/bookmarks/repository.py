from sqlmodel import Session, select

from ft_transcendence.app.features.bookmarks.model import Bookmark
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.posts.service import filter_visible_posts


def get_bookmark(db: Session, post_id: int, account_id: int) -> Bookmark | None:
    return db.exec(
        select(Bookmark).where(
            Bookmark.post_id == post_id,
            Bookmark.account_id == account_id,
        )
    ).first()


def add_bookmark(db: Session, bookmark: Bookmark) -> None:
    db.add(bookmark)
    db.commit()


def delete_bookmark(db: Session, bookmark: Bookmark) -> None:
    db.delete(bookmark)
    db.commit()


def get_bookmarked_page(db: Session, account_id: int, cursor, limit: int):
    statement = filter_visible_posts(
        select(Post, Bookmark)
        .join(Bookmark, Bookmark.post_id == Post.id)
        .where(Bookmark.account_id == account_id),
        account_id,
    )
    if cursor is not None:
        statement = statement.where(cursor)
    statement = statement.order_by(Bookmark.created_at.desc(), Bookmark.id.desc())
    rows = db.exec(statement.limit(limit + 1)).all()
    return rows[:limit], len(rows) > limit
