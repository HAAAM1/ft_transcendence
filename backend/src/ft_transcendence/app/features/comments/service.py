from collections.abc import Sequence

from fastapi import HTTPException, status
from sqlalchemy import and_, or_
from sqlmodel import Session

from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor
from ft_transcendence.app.core.database import ADMIN_ROLE_NAME
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.comments import repository
from ft_transcendence.app.features.comments.model import Comment
from ft_transcendence.app.features.comments.schema import (
    CommentAuthorRead,
    CommentCreate,
    CommentRead,
    PaginatedComments,
)


def build_comment_reads(db: Session, comments: Sequence[Comment]) -> list[CommentRead]:
    if not comments:
        return []

    comment_ids = [comment.id for comment in comments]
    account_ids = {comment.user_id for comment in comments}
    profiles = repository.get_profiles_by_account_id(db, account_ids)
    reply_counts = repository.get_reply_counts(db, comment_ids)

    results: list[CommentRead] = []
    for comment in comments:
        profile = profiles.get(comment.user_id)
        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found",
            )
        results.append(
            CommentRead(
                id=comment.id,
                post_id=comment.post_id,
                content=comment.content,
                creation_date=comment.creation_date,
                author=CommentAuthorRead(
                    account_id=profile.account_id,
                    display_name=profile.display_name,
                    avatar_url=profile.avatar_url,
                ),
                reply_count=reply_counts.get(comment.id, 0),
            )
        )
    return results


def _require_post(db: Session, post_id: int) -> None:
    if repository.get_post(db, post_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )


def _require_post_comment(db: Session, post_id: int, comment_id: int) -> Comment:
    _require_post(db, post_id)
    comment = repository.get_comment(db, comment_id)
    if comment is None or comment.post_id != post_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comment not found",
        )
    return comment


def create_comment(
    db: Session,
    post_id: int,
    account_id: int,
    payload: CommentCreate,
) -> CommentRead:
    _require_post(db, post_id)
    profile = repository.get_profile(db, account_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    new_comment = repository.add_comment(
        db,
        Comment(
            post_id=post_id,
            user_id=account_id,
            content=payload.content,
        ),
    )
    return CommentRead(
        id=new_comment.id,
        post_id=new_comment.post_id,
        content=new_comment.content,
        creation_date=new_comment.creation_date,
        author=CommentAuthorRead(
            account_id=profile.account_id,
            display_name=profile.display_name,
            avatar_url=profile.avatar_url,
        ),
        reply_count=0,
    )


def list_comments(
    db: Session,
    post_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedComments:
    _require_post(db, post_id)

    cursor_clause = None
    if cursor is not None:
        cursor_created_at, cursor_id = decode_cursor(cursor)
        cursor_clause = or_(
            Comment.creation_date < cursor_created_at,
            and_(
                Comment.creation_date == cursor_created_at,
                Comment.id < cursor_id,
            ),
        )

    comments, has_next = repository.get_comments_page(db, post_id, cursor_clause, limit)
    next_cursor = None
    if has_next:
        last_comment = comments[-1]
        next_cursor = encode_cursor(last_comment.creation_date, last_comment.id)

    return PaginatedComments(
        comments=build_comment_reads(db, comments),
        cursor=next_cursor,
    )


def get_comment(db: Session, post_id: int, comment_id: int) -> CommentRead:
    comment = _require_post_comment(db, post_id, comment_id)
    return build_comment_reads(db, [comment])[0]


def delete_comment(
    db: Session,
    post_id: int,
    comment_id: int,
    current_account: Account,
) -> None:
    comment = _require_post_comment(db, post_id, comment_id)
    if comment.user_id != current_account.id:
        role = (
            repository.get_role(db, current_account.role_id)
            if current_account.role_id is not None
            else None
        )
        if role is None or role.name != ADMIN_ROLE_NAME:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot delete another account's comment",
            )

    repository.delete_comment(db, comment)
