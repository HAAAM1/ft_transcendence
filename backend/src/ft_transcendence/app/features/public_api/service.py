from fastapi import HTTPException, status
from sqlmodel import Session

from ft_transcendence.app.features.api_keys.model import APIKey
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.posts.schema import PostCreate, PostRead
from ft_transcendence.app.features.posts.service import build_post_reads
from ft_transcendence.app.features.profiles.model import Profile
from ft_transcendence.app.features.public_api import repository
from ft_transcendence.app.features.public_api.schema import PublicPostReplace


def create_post(db: Session, api_key: APIKey, payload: PostCreate) -> PostRead:
    if db.get(Profile, api_key.account_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )
    post = repository.save(
        db,
        Post(
            account_id=api_key.account_id,
            content=payload.content,
        ),
    )
    return build_post_reads(db, [post], api_key.account_id)[0]


def get_post(db: Session, api_key: APIKey, post_id: int) -> PostRead:
    post = repository.get_post(db, post_id, api_key.account_id)
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return build_post_reads(db, [post], api_key.account_id)[0]


def replace_post(
    db: Session,
    api_key: APIKey,
    post_id: int,
    payload: PublicPostReplace,
) -> PostRead:
    post = repository.get_post(db, post_id, api_key.account_id)
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    post.content = payload.content
    post = repository.save(db, post)
    return build_post_reads(db, [post], api_key.account_id)[0]


def delete_post(db: Session, api_key: APIKey, post_id: int) -> None:
    post = repository.get_post(db, post_id, api_key.account_id)
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    repository.delete(db, post)
