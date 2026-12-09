from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, func, or_
from sqlmodel import Session, select

from ft_transcendence.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.models.account import Account
from ft_transcendence.models.comment import Comment
from ft_transcendence.models.post import (
    PaginatedPosts,
    Post,
    PostAuthorRead,
    PostCreate,
    PostRead,
    PostSearchResult,
)
from ft_transcendence.models.post_like import PostLike
from ft_transcendence.models.profile import Profile
from ft_transcendence.routers.accounts import decode_cursor, encode_cursor
from ft_transcendence.types import TrimmedStr

account_post_router = APIRouter(
    prefix="/accounts/{account_id}/posts",
    tags=["posts"],
)


def _build_post_reads(
    db: Session,
    posts: Sequence[Post],
    current_account_id: int,
) -> list[PostRead]:
    """Hydrate Post ORM rows into PostRead schemas with author and engagement data."""
    if not posts:
        return []

    post_ids = [post.id for post in posts]
    account_ids = {post.account_id for post in posts}

    profiles = db.exec(
        select(Profile).where(Profile.account_id.in_(account_ids))
    ).all()
    profiles_by_account_id = {profile.account_id: profile for profile in profiles}

    like_counts = dict(
        db.exec(
            select(PostLike.post_id, func.count(PostLike.id))
            .where(PostLike.post_id.in_(post_ids))
            .group_by(PostLike.post_id)
        ).all()
    )
    comment_counts = dict(
        db.exec(
            select(Comment.post_id, func.count(Comment.id))
            .where(Comment.post_id.in_(post_ids))
            .group_by(Comment.post_id)
        ).all()
    )
    liked_post_ids = set(
        db.exec(
            select(PostLike.post_id).where(
                PostLike.post_id.in_(post_ids),
                PostLike.account_id == current_account_id,
            )
        ).all()
    )

    results: list[PostRead] = []
    for post in posts:
        profile = profiles_by_account_id.get(post.account_id)
        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found",
            )
        results.append(
            PostRead(
                id=post.id,
                content=post.content,
                created_at=post.created_at,
                author=PostAuthorRead(
                    account_id=profile.account_id,
                    display_name=profile.display_name,
                    avatar_url=profile.avatar_url,
                ),
                like_count=like_counts.get(post.id, 0),
                comment_count=comment_counts.get(post.id, 0),
                liked_by_me=post.id in liked_post_ids,
            )
        )
    return results


@account_post_router.post("", response_model=PostRead, status_code=201)
def create_post(
    account_id: int,
    post: PostCreate,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.create"))],
) -> PostRead:
    """Create a new post for an account."""
    if current_account.id != account_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot create a post for another account",
        )

    profile = db.get(Profile, current_account.id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    new_post = Post(
        account_id=current_account.id,
        content=post.content,
    )
    db.add(new_post)
    db.commit()
    db.refresh(new_post)

    return PostRead(
        id=new_post.id,
        content=new_post.content,
        created_at=new_post.created_at,
        author=PostAuthorRead(
            account_id=profile.account_id,
            display_name=profile.display_name,
            avatar_url=profile.avatar_url,
        ),
        like_count=0,
        comment_count=0,
        liked_by_me=False,
    )


@account_post_router.get("", response_model=PaginatedPosts)
def get_posts(
    account_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """Retrieve posts for an account after cursor."""
    account = db.get(Account, account_id)
    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    statement = select(Post).where(Post.account_id == account_id)

    if cursor is not None:
        cursor_created_at, cursor_id = decode_cursor(cursor)
        statement = statement.where(
            or_(
                Post.created_at < cursor_created_at,
                and_(
                    Post.created_at == cursor_created_at,
                    Post.id < cursor_id,
                ),
            )
        )

    statement = statement.order_by(
        Post.created_at.desc(),
        Post.id.desc(),
    )
    posts = db.exec(statement.limit(limit + 1)).all()
    has_next = len(posts) > limit
    posts = posts[:limit]

    next_cursor = None
    if has_next:
        last_post = posts[-1]
        next_cursor = encode_cursor(last_post.created_at, last_post.id)

    return PaginatedPosts(
        posts=_build_post_reads(db, posts, current_account.id),
        cursor=next_cursor,
    )


post_router = APIRouter(prefix="/posts", tags=["posts"])


@post_router.get("", response_model=PostSearchResult)
def search_posts(
    q: TrimmedStr,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PostSearchResult:
    """Search posts by content keyword across all accounts."""
    pass


@post_router.get("/friends", response_model=PaginatedPosts)
def get_friends_posts(
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """List posts created by accepted friends of the authenticated account.

    Friendships are considered in either direction. Pending requests and posts
    from unrelated accounts are excluded. Results are ordered newest first and
    paginated using the returned cursor.
    """
    pass


@post_router.get("/liked", response_model=PaginatedPosts)
def get_liked_posts(
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """List posts liked by the authenticated account.

    Each returned post has ``liked_by_me`` set to true. Results are ordered by
    the post creation date, newest first, and paginated using the returned
    cursor. Posts the account has unliked are excluded.
    """
    pass


@post_router.get("/{post_id}", response_model=PostRead)
def get_post(post_id: int) -> PostRead:
    """Retrieve a single post by ID."""
    pass


@post_router.delete("/{post_id}", status_code=204)
def delete_post(post_id: int) -> None:
    """Delete a post."""
    pass
