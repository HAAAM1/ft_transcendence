from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Query, status
from fastapi.responses import FileResponse
from ft_transcendence.app.features.uploads.model import UploadedFile
from ft_transcendence.app.features.uploads.service import save_post_image
from sqlmodel import select

from ft_transcendence.app.core.database import ADMIN_ROLE_NAME
from ft_transcendence.app.core.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.societies.model import Society, SocietyMember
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

POST_SEARCH_PAGE_SIZE = 20

account_post_router = APIRouter(
    prefix="/accounts/{account_id}/posts",
    tags=["posts"],
)


@account_post_router.post("", response_model=PostRead, status_code=201)
def create_post(
    account_id: int,
    post: Annotated[PostCreate, Form(media_type="multipart/form-data")],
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
    if post.file is not None:
        path = save_post_image(post.file)
        attachment = UploadedFile(path=str(path))
        new_post.attachment = attachment
    db.add(new_post)
    db.commit()
    db.refresh(new_post)

    return PostRead(
        id=new_post.id,
        content=new_post.content,
        created_at=new_post.created_at,
        attachment_url=new_post.attachment_url,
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

    statement = select(Post).where(
        Post.account_id == account_id,
        Post.society_id.is_(None),
    )

    return _paginate_posts(db, statement, current_account.id, cursor, limit)


post_router = APIRouter(prefix="/posts", tags=["posts"])


@post_router.get("", response_model=PostSearchResult)
def search_posts(
    q: Annotated[TrimmedStr, Query(min_length=1)],
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.read"))],
    offset: Annotated[int, Query(ge=0)] = 0,
) -> PostSearchResult:
    """Search posts by content keyword across all accounts."""
    # Escape SQL LIKE wildcards (\, %, _) in the search query so characters like "%" match literally.
    escaped_q = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    # Build a case-insensitive substring filter (`ILIKE '%keyword%'` in PostgreSQL).
    statement = select(Post).where(
        Post.society_id.is_(None),
        Post.content.ilike(f"%{escaped_q}%", escape="\\"),
    )

    # Fetch one extra row to tell whether another page exists.
    posts = db.exec(
        statement.order_by(Post.created_at.desc(), Post.id.desc())
        .offset(offset)
        .limit(POST_SEARCH_PAGE_SIZE + 1)
    ).all()
    next_offset = (
        offset + POST_SEARCH_PAGE_SIZE if len(posts) > POST_SEARCH_PAGE_SIZE else None
    )

    return PostSearchResult(
        posts=_build_post_reads(db, posts[:POST_SEARCH_PAGE_SIZE], current_account.id),
        next_offset=next_offset,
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
    if post.society_id is not None:
        society = db.get(Society, post.society_id)
        if society is not None and not society.is_public:
            membership = db.exec(
                select(SocietyMember).where(
                    SocietyMember.society_id == society.id,
                    SocietyMember.account_id == current_account.id,
                )
            ).first()
            if membership is None:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You must be a member of this private society to view its posts",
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


@post_router.get("/{post_id}/attachement", response_class=FileResponse)
def stream_post_attachment(post_id: int, db: SessionDep) -> FileResponse:
    post = db.get(Post, post_id)
    if post is None or post.attachment is None or post.attachment.deleted:
        raise HTTPException(status_code=404, detail="Attachment not found")

    path = Path(post.attachment.path)
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Attachment not found")

    return FileResponse(path)
