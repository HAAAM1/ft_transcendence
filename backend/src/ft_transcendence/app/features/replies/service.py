from sqlmodel import Session

from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.posts.model import PostDepth
from ft_transcendence.app.features.posts.schema import PaginatedPosts, PostRead
from ft_transcendence.app.features.posts.service import (
    create_child_post,
    delete_child_post,
    get_child_post,
    list_child_posts,
)
from ft_transcendence.app.features.replies.schema import ReplyCreate


def create_reply(
    db: Session,
    comment_id: int,
    account_id: int,
    payload: ReplyCreate,
) -> PostRead:
    return create_child_post(
        db,
        comment_id,
        account_id,
        payload.content,
        expected_parent_depth=PostDepth.COMMENT,
        parent_not_found_detail="Comment not found",
    )


def list_replies(
    db: Session,
    comment_id: int,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedPosts:
    return list_child_posts(
        db,
        comment_id,
        current_account_id,
        cursor,
        limit,
        ascending=True,
        expected_parent_depth=PostDepth.COMMENT,
        parent_not_found_detail="Comment not found",
    )


def get_reply(
    db: Session,
    comment_id: int,
    reply_id: int,
    current_account_id: int,
) -> PostRead:
    return get_child_post(
        db,
        comment_id,
        reply_id,
        current_account_id,
        expected_parent_depth=PostDepth.COMMENT,
        parent_not_found_detail="Comment not found",
        child_not_found_detail="Reply not found",
    )


def delete_reply(
    db: Session,
    comment_id: int,
    reply_id: int,
    current_account: Account,
) -> None:
    delete_child_post(
        db,
        comment_id,
        reply_id,
        current_account,
        expected_parent_depth=PostDepth.COMMENT,
        parent_not_found_detail="Comment not found",
        child_not_found_detail="Reply not found",
        forbidden_detail="You cannot delete another account's reply",
    )
