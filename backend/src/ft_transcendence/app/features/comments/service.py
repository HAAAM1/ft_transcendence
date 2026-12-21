from sqlmodel import Session

from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.comments.schema import CommentCreate
from ft_transcendence.app.features.posts.model import PostDepth
from ft_transcendence.app.features.posts.schema import PaginatedPosts, PostRead
from ft_transcendence.app.features.posts.service import (
    create_child_post,
    delete_child_post,
    get_child_post,
    list_child_posts,
)


def create_comment(
    db: Session,
    post_id: int,
    account_id: int,
    payload: CommentCreate,
) -> PostRead:
    return create_child_post(
        db,
        post_id,
        account_id,
        payload.content,
        expected_parent_depth=PostDepth.POST,
        parent_not_found_detail="Post not found",
    )


def list_comments(
    db: Session,
    post_id: int,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedPosts:
    return list_child_posts(
        db,
        post_id,
        current_account_id,
        cursor,
        limit,
        ascending=False,
        expected_parent_depth=PostDepth.POST,
        parent_not_found_detail="Post not found",
    )


def get_comment(
    db: Session,
    post_id: int,
    comment_id: int,
    current_account_id: int,
) -> PostRead:
    return get_child_post(
        db,
        post_id,
        comment_id,
        current_account_id,
        expected_parent_depth=PostDepth.POST,
        parent_not_found_detail="Post not found",
        child_not_found_detail="Comment not found",
    )


def delete_comment(
    db: Session,
    post_id: int,
    comment_id: int,
    current_account: Account,
) -> None:
    delete_child_post(
        db,
        post_id,
        comment_id,
        current_account,
        expected_parent_depth=PostDepth.POST,
        parent_not_found_detail="Post not found",
        child_not_found_detail="Comment not found",
        forbidden_detail="You cannot delete another account's comment",
    )
