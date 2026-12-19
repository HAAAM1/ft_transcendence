from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlmodel import select

from ft_transcendence.app.core.database import ADMIN_ROLE_NAME
from ft_transcendence.app.core.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.posts.schema import PaginatedPosts, PostAuthorRead, PostCreate, PostRead, PostSearchResult
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.profiles.model import Profile
from ft_transcendence.app.features.authorization.model import Role
from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor
from ft_transcendence.app.common.types import TrimmedStr
from ft_transcendence.app.features.posts.service import (
    build_post_reads as _build_post_reads,
    paginate_posts as _paginate_posts,
)

account_post_router = APIRouter(
    prefix="/accounts/{account_id}/posts",
    tags=["posts"],
)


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
        bookmarked_by_me=False,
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

    return _paginate_posts(db, statement, current_account.id, cursor, limit)


post_router = APIRouter(prefix="/posts", tags=["posts"])


@post_router.get("", response_model=PostSearchResult)
def search_posts(
    q: Annotated[TrimmedStr, Query(min_length=1)],
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.read"))],
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PostSearchResult:
    """Search posts by content keyword across all accounts."""
    escaped_q = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    statement = select(Post).where(Post.content.ilike(f"%{escaped_q}%", escape="\\"))

    total = db.exec(select(func.count()).select_from(statement.subquery())).one()

    posts = db.exec(
        statement.order_by(Post.created_at.desc(), Post.id.desc())
        .offset(offset)
        .limit(limit)
    ).all()

    return PostSearchResult(
        posts=_build_post_reads(db, posts, current_account.id),
        total=total,
        offset=offset,
        limit=limit,
    )


@post_router.get("/{post_id}", response_model=PostRead)
def get_post(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.read"))],
) -> PostRead:
    """Retrieve a single post by ID."""
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    return _build_post_reads(db, [post], current_account.id)[0]


@post_router.delete("/{post_id}", status_code=204)
def delete_post(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.delete"))],
) -> None:
    """Delete a post."""
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    if post.account_id != current_account.id:
        role = (
            db.get(Role, current_account.role_id)
            if current_account.role_id is not None
            else None
        )
        if role is None or role.name != ADMIN_ROLE_NAME:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot delete another account's post",
            )

    db.delete(post)
    db.commit()
