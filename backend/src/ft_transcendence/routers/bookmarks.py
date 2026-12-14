from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, or_
from sqlmodel import select

from ft_transcendence.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.models.bookmark import Bookmark, BookmarkStatus
from ft_transcendence.models.post import PaginatedPosts, Post
from ft_transcendence.routers.accounts import decode_cursor, encode_cursor
from ft_transcendence.routers.posts import _build_post_reads

# Router for saving/removing a bookmark on a specific post: /posts/{post_id}/bookmarks
post_bookmark_router = APIRouter(prefix="/posts/{post_id}", tags=["bookmarks"])

# Router for listing the authenticated user's saved bookmarks: /bookmarks
bookmark_router = APIRouter(prefix="/bookmarks", tags=["bookmarks"])


@post_bookmark_router.post("/bookmarks", response_model=BookmarkStatus, status_code=201)
def bookmark_post(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("bookmarks.create"))],
) -> BookmarkStatus:
    """Save a post to the authenticated user's bookmarks."""
    # Ensure the post exists before creating a bookmark for it.
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    # Check if the user already bookmarked this post so we return 409 Conflict instead of a DB error.
    existing_bookmark = db.exec(
        select(Bookmark).where(
            Bookmark.post_id == post_id,
            Bookmark.account_id == current_account.id,
        )
    ).first()
    if existing_bookmark is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Post already bookmarked",
        )

    # Persist the new Bookmark link row in PostgreSQL.
    new_bookmark = Bookmark(
        post_id=post_id,
        account_id=current_account.id,
    )
    db.add(new_bookmark)
    db.commit()

    return BookmarkStatus(post_id=post_id, bookmarked=True)


@post_bookmark_router.delete("/bookmarks", status_code=204)
def unbookmark_post(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("bookmarks.delete"))],
) -> None:
    """Remove a post from the authenticated user's bookmarks."""
    # Verify the post exists so unknown post IDs return 404.
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    # Find the bookmark owned by the authenticated account for this post.
    existing_bookmark = db.exec(
        select(Bookmark).where(
            Bookmark.post_id == post_id,
            Bookmark.account_id == current_account.id,
        )
    ).first()
    if existing_bookmark is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bookmark not found",
        )

    # Delete the Bookmark row and commit.
    db.delete(existing_bookmark)
    db.commit()


@bookmark_router.get("", response_model=PaginatedPosts)
def get_bookmarked_posts(
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("bookmarks.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """List posts bookmarked by the authenticated user, ordered by most recently bookmarked."""
    # Select (Post, Bookmark) pairs joined on post_id so we can sort and paginate by when the user
    # saved each bookmark (`Bookmark.created_at`) while returning full Post objects.
    statement = (
        select(Post, Bookmark)
        .join(Bookmark, Bookmark.post_id == Post.id)
        .where(Bookmark.account_id == current_account.id)
    )

    # When a cursor token is present, decode (Bookmark.created_at, Bookmark.id) and fetch older bookmarks.
    if cursor is not None:
        cursor_created_at, cursor_id = decode_cursor(cursor)
        statement = statement.where(
            or_(
                Bookmark.created_at < cursor_created_at,
                and_(
                    Bookmark.created_at == cursor_created_at,
                    Bookmark.id < cursor_id,
                ),
            )
        )

    # Order newest-bookmarked first, using Bookmark.id as a deterministic tie-breaker.
    statement = statement.order_by(
        Bookmark.created_at.desc(),
        Bookmark.id.desc(),
    )

    # Fetch `limit + 1` pairs to detect if another page exists without an extra COUNT(*) query.
    rows = db.exec(statement.limit(limit + 1)).all()
    has_next = len(rows) > limit
    rows = rows[:limit]

    # Unpack the Post ORM objects and encode the last returned Bookmark into `next_cursor` if needed.
    posts = [post for post, _ in rows]
    next_cursor = None
    if has_next:
        _, last_bookmark = rows[-1]
        next_cursor = encode_cursor(last_bookmark.created_at, last_bookmark.id)

    return PaginatedPosts(
        posts=_build_post_reads(db, posts, current_account.id),
        cursor=next_cursor,
    )
