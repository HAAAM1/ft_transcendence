from sqlmodel import Session

from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.comments.schema import CommentCreate
from ft_transcendence.app.features.posts.schema import PaginatedPosts, PostRead
from ft_transcendence.app.features.posts.service import (
    create_comment as create_comment_post,
)
from ft_transcendence.app.features.posts.service import (
    delete_comment as delete_comment_post,
)
from ft_transcendence.app.features.posts.service import (
    get_comment as get_comment_post,
)
from ft_transcendence.app.features.posts.service import (
    list_comments as list_comment_posts,
)


def create_comment(
    db: Session,
    post_id: int,
    account_id: int,
    payload: CommentCreate,
) -> PostRead:
    return create_comment_post(db, post_id, account_id, payload.content)


def list_comments(
    db: Session,
    post_id: int,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedPosts:
    return list_comment_posts(db, post_id, current_account_id, cursor, limit)


def get_comment(
    db: Session,
    post_id: int,
    comment_id: int,
    current_account_id: int,
) -> PostRead:
    return get_comment_post(db, post_id, comment_id, current_account_id)


def delete_comment(
    db: Session,
    post_id: int,
    comment_id: int,
    current_account: Account,
) -> None:
    delete_comment_post(db, post_id, comment_id, current_account)
