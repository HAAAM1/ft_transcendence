from fastapi import HTTPException
from sqlmodel import Session

from ft_transcendence.app.features.api_keys.model import APIKey
from ft_transcendence.app.features.posts.model import Post, PostDepth
from ft_transcendence.app.features.posts.schema import PostCreate, PostRead
from ft_transcendence.app.features.posts.service import build_post_reads, resolve_parent_post
from ft_transcendence.app.features.public_api import repository
from ft_transcendence.app.features.public_api.schema import PublicPostReplace


def create_post(db: Session, api_key: APIKey, payload: PostCreate) -> PostRead:
    depth = PostDepth.POST
    society_id = None
    if payload.parent_id is not None:
        depth, society_id = resolve_parent_post(db, payload.parent_id, api_key.account_id)

    post = repository.save(
        db,
        Post(
            account_id=api_key.account_id,
            content=payload.content,
            parent_id=payload.parent_id,
            depth=depth,
            society_id=society_id,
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
