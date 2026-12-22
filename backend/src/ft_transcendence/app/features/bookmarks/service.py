from fastapi import HTTPException, status
from sqlalchemy import and_, or_
from sqlmodel import Session

from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor
from ft_transcendence.app.features.bookmarks import repository
from ft_transcendence.app.features.bookmarks.model import Bookmark
from ft_transcendence.app.features.bookmarks.schema import BookmarkStatus
from ft_transcendence.app.features.posts.schema import PaginatedPosts
from ft_transcendence.app.features.posts.service import (
    build_post_reads,
    require_post_access,
)


def create_bookmark(db: Session, post_id: int, account_id: int) -> BookmarkStatus:
    require_post_access(db, post_id, account_id)
    if repository.get_bookmark(db, post_id, account_id) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Post already bookmarked",
        )
    repository.add_bookmark(db, Bookmark(post_id=post_id, account_id=account_id))
    return BookmarkStatus(post_id=post_id, bookmarked=True)


def remove_bookmark(db: Session, post_id: int, account_id: int) -> None:
    require_post_access(db, post_id, account_id)
    bookmark = repository.get_bookmark(db, post_id, account_id)
    if bookmark is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bookmark not found")
    repository.delete_bookmark(db, bookmark)


def list_bookmarked_posts(
    db: Session,
    account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedPosts:
    cursor_clause = None
    if cursor is not None:
        cursor_created_at, cursor_id = decode_cursor(cursor)
        cursor_clause = or_(
            Bookmark.created_at < cursor_created_at,
            and_(Bookmark.created_at == cursor_created_at, Bookmark.id < cursor_id),
        )

    rows, has_next = repository.get_bookmarked_page(
        db,
        account_id,
        cursor_clause,
        limit,
    )
    posts = [post for post, _ in rows]
    next_cursor = None
    if has_next:
        _, last_bookmark = rows[-1]
        next_cursor = encode_cursor(last_bookmark.created_at, last_bookmark.id)
    return PaginatedPosts(
        posts=build_post_reads(db, posts, account_id),
        cursor=next_cursor,
    )
