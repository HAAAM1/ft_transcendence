from fastapi import HTTPException, status
from sqlmodel import Session

from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.posts.schema import (
    PaginatedPosts,
    PostAuthorRead,
    PostCreate,
    PostRead,
)
from ft_transcendence.app.features.posts.service import build_post_reads, paginate_posts
from ft_transcendence.app.features.societies import repository
from ft_transcendence.app.features.societies.common import (
    is_global_admin,
    require_membership,
    require_society,
)
from ft_transcendence.app.features.societies.model import SocietyRole
from ft_transcendence.app.features.societies.schema import SocietyPostUpdate
from ft_transcendence.app.features.uploads.model import UploadedFile
from ft_transcendence.app.features.uploads.service import save_post_image


def create_society_post(
    db: Session,
    society_id: int,
    current_account_id: int,
    payload: PostCreate,
) -> PostRead:
    require_society(db, society_id)
    require_membership(db, society_id, current_account_id)

    profile = repository.get_profile(db, current_account_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    new_post = Post(
        account_id=current_account_id,
        society_id=society_id,
        content=payload.content,
    )
    if payload.file is not None:
        path = save_post_image(payload.file)
        new_post.attachment = UploadedFile(path=str(path))

    new_post = repository.save_post(db, new_post)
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
        society_id=society_id,
    )


def list_society_posts(
    db: Session,
    society_id: int,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedPosts:
    society = require_society(db, society_id)
    if not society.is_public:
        require_membership(db, society_id, current_account_id)

    statement = repository.list_society_posts_statement(society_id)
    return paginate_posts(db, statement, current_account_id, cursor, limit)


def update_society_post(
    db: Session,
    society_id: int,
    post_id: int,
    current_account_id: int,
    payload: SocietyPostUpdate,
) -> PostRead:
    require_society(db, society_id)
    member = require_membership(db, society_id, current_account_id)

    post = repository.get_society_post(db, society_id, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )
    if post.account_id != current_account_id and member.role not in {
        SocietyRole.owner,
        SocietyRole.moderator,
    }:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot update another member's post",
        )

    post.content = payload.content
    post = repository.save_post(db, post)
    return build_post_reads(db, [post], current_account_id)[0]


def delete_society_post(
    db: Session,
    society_id: int,
    post_id: int,
    current_account: Account,
) -> None:
    require_society(db, society_id)
    post = repository.get_society_post(db, society_id, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    if post.account_id != current_account.id and not is_global_admin(db, current_account):
        member = require_membership(db, society_id, current_account.id)
        if member.role not in {SocietyRole.owner, SocietyRole.moderator}:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot delete another member's post",
            )

    repository.delete_post(db, post)
