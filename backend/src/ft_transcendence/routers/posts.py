from collections.abc import Sequence
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Query, status
from fastapi.responses import FileResponse
from sqlalchemy import and_, func, or_
from sqlmodel import Session, select

from ft_transcendence.database import ADMIN_ROLE_NAME
from ft_transcendence.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.models.account import Account
from ft_transcendence.models.bookmark import Bookmark
from ft_transcendence.models.comment import Comment
from ft_transcendence.models.friendship import Friendship, FriendshipStatus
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
from ft_transcendence.models.role import Role
from ft_transcendence.models.uploadedFile import UploadedFile
from ft_transcendence.routers.accounts import decode_cursor, encode_cursor
from ft_transcendence.types import TrimmedStr
from ft_transcendence.utils.fileupload import save_post_image

POST_SEARCH_PAGE_SIZE = 20

# Router for endpoints scoped to a single author account: /accounts/{account_id}/posts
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
    # Short-circuit on empty pages so we do not issue unnecessary SQL queries (or empty `IN ()` clauses).
    if not posts:
        return []

    # Collect every post ID and unique author account ID in this page so all related data is loaded
    # in 5 constant queries instead of running queries inside a loop (avoiding the N+1 query problem).
    post_ids = [post.id for post in posts]
    account_ids = {post.account_id for post in posts}

    # Query 1: Fetch all author profiles needed for this page in one SELECT ... WHERE account_id IN (...).
    profiles = db.exec(
        select(Profile).where(Profile.account_id.in_(account_ids))
    ).all()
    # Index profiles by account_id in a dictionary for O(1) lookup while assembling each PostRead.
    profiles_by_account_id = {profile.account_id: profile for profile in profiles}

    # Query 2: Count likes per post in PostgreSQL using GROUP BY instead of loading all PostLike rows.
    # db.exec(...) returns (post_id, count) tuples, which dict(...) turns into {post_id: count}.
    like_counts = dict(
        db.exec(
            select(PostLike.post_id, func.count(PostLike.id))
            .where(PostLike.post_id.in_(post_ids))
            .group_by(PostLike.post_id)
        ).all()
    )
    # Query 3: Count comments per post in PostgreSQL using GROUP BY.
    comment_counts = dict(
        db.exec(
            select(Comment.post_id, func.count(Comment.id))
            .where(Comment.post_id.in_(post_ids))
            .group_by(Comment.post_id)
        ).all()
    )
    # Query 4: Fetch only the IDs of posts in this batch that the current user has liked,
    # stored in a set so membership checks (`post.id in liked_post_ids`) are O(1).
    liked_post_ids = set(
        db.exec(
            select(PostLike.post_id).where(
                PostLike.post_id.in_(post_ids),
                PostLike.account_id == current_account_id,
            )
        ).all()
    )
    # Query 5: Fetch only the IDs of posts in this batch that the current user has bookmarked.
    bookmarked_post_ids = set(
        db.exec(
            select(Bookmark.post_id).where(
                Bookmark.post_id.in_(post_ids),
                Bookmark.account_id == current_account_id,
            )
        ).all()
    )

    # Assemble the final list of PostRead response models in the exact same order as `posts`.
    results: list[PostRead] = []
    for post in posts:
        # Look up the post author's profile from the pre-fetched map.
        profile = profiles_by_account_id.get(post.account_id)
        # Guard against missing profile rows so FastAPI returns a clean 404 instead of crashing.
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
                attachment_url=post.attachment_url,
                author=PostAuthorRead(
                    account_id=profile.account_id,
                    display_name=profile.display_name,
                    avatar_url=profile.avatar_url,
                ),
                # GROUP BY omits posts that have 0 likes/comments, so default missing keys to 0.
                like_count=like_counts.get(post.id, 0),
                comment_count=comment_counts.get(post.id, 0),
                liked_by_me=post.id in liked_post_ids,
                bookmarked_by_me=post.id in bookmarked_post_ids,
            )
        )
    return results


def _paginate_posts(
    db: Session,
    statement,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedPosts:
    """Apply newest-first keyset cursor pagination to a Post select statement."""
    # If the client sent a cursor from a previous page, decode its (created_at, id) boundary
    # and restrict the query to posts strictly older than that boundary.
    if cursor is not None:
        # decode_cursor base64-decodes the opaque token and validates that the timestamp includes a timezone.
        cursor_created_at, cursor_id = decode_cursor(cursor)
        # Since posts are sorted DESC by (created_at, id), "older" means either an earlier timestamp
        # or the exact same timestamp with a smaller ID as a deterministic tie-breaker.
        statement = statement.where(
            or_(
                Post.created_at < cursor_created_at,
                and_(
                    Post.created_at == cursor_created_at,
                    Post.id < cursor_id,
                ),
            )
        )

    # Order newest first; adding Post.id.desc() guarantees stable ordering when two posts share a timestamp.
    statement = statement.order_by(
        Post.created_at.desc(),
        Post.id.desc(),
    )
    # Fetch `limit + 1` rows as a lookahead trick: if an extra row comes back, we know another page
    # exists without paying for an extra COUNT(*) query.
    posts = db.exec(statement.limit(limit + 1)).all()
    has_next = len(posts) > limit
    # Trim the extra lookahead row so at most `limit` posts are returned to the client.
    posts = posts[:limit]

    # Only build a cursor token when there are more rows beyond this page.
    next_cursor = None
    if has_next:
        last_post = posts[-1]
        # Encode the last returned post's (created_at, id) into an opaque URL-safe base64 token.
        next_cursor = encode_cursor(last_post.created_at, last_post.id)

    return PaginatedPosts(
        posts=_build_post_reads(db, posts, current_account_id),
        cursor=next_cursor,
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
    # Behind the scenes, FastAPI has already:
    # 1. Stripped and validated `post.content` via PostCreate / TrimmedStr (returning 422 if empty/too long).
    # 2. Resolved `current_account` from the session_id cookie (returning 401 if missing/expired).
    # 3. Verified the user's role grants the "posts.create" permission (returning 403 if not).

    # Ownership check: prevent an authenticated user from creating posts under someone else's account ID.
    if current_account.id != account_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot create a post for another account",
        )

    # Load the author's Profile row so we can embed display_name and avatar_url in PostRead.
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
    # Construct the ORM entity; `id` is generated by PostgreSQL and `created_at` defaults to UTC now.
    
    # Stage the INSERT in SQLAlchemy's unit-of-work session.
    db.add(new_post)
    # Execute the INSERT and commit the transaction so the post is persisted.
    db.commit()
    # Reload server-generated fields (like `new_post.id`) onto the Python object.
    db.refresh(new_post)

    # Return the new post immediately; a brand-new post starts with 0 likes, 0 comments, and no bookmark.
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
    # Check that the target account exists first so unknown IDs return 404 instead of an empty list.
    account = db.get(Account, account_id)
    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    # Base query selecting only posts authored by `account_id`.
    statement = select(Post).where(Post.account_id == account_id)

    # Delegate cursor filtering, newest-first sorting, limit+1 lookahead, and PostRead hydration.
    return _paginate_posts(db, statement, current_account.id, cursor, limit)


# Router for global post endpoints: /posts, /posts/friends, /posts/liked, /posts/{post_id}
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
    statement = select(Post).where(Post.content.ilike(f"%{escaped_q}%", escape="\\"))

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


@post_router.get("/friends", response_model=PaginatedPosts)
def get_friends_posts(
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """List posts created by accepted friends of the authenticated account.

    Friendships are considered in either direction. Pending requests and posts
    from unrelated accounts are excluded. Results are ordered newest first and
    paginated using the returned cursor.
    """
    # Query all accepted friendships where the authenticated account is either requester or addressee.
    friendships = db.exec(
        select(Friendship).where(
            and_(
                Friendship.status == FriendshipStatus.accepted,
                or_(
                    Friendship.requester_id == current_account.id,
                    Friendship.addressee_id == current_account.id,
                ),
            )
        )
    ).all()

    # From each friendship row, extract the *other* user's account ID (the friend, not current_account).
    friend_ids = {
        friendship.addressee_id
        if friendship.requester_id == current_account.id
        else friendship.requester_id
        for friendship in friendships
    }
    # If the user has no accepted friends, return an empty page immediately without querying posts.
    if not friend_ids:
        return PaginatedPosts(posts=[], cursor=None)

    # Restrict posts to those authored by accepted friends and apply newest-first cursor pagination.
    statement = select(Post).where(Post.account_id.in_(friend_ids))
    return _paginate_posts(db, statement, current_account.id, cursor, limit)


@account_post_router.get("/liked", response_model=PaginatedPosts)
def get_liked_posts(
    account_id : int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """List posts liked by the authenticated account.

    Each returned post has ``liked_by_me`` set to true. Results are ordered by
    the post creation date, newest first, and paginated using the returned
    cursor. Posts the account has unliked are excluded.
    """
    # Inner-join Post with PostLike filtered to the current account so only currently liked posts match
    # (unliked posts have had their PostLike row deleted, so they are automatically excluded).
    statement = (
        select(Post)
        .join(PostLike, PostLike.post_id == Post.id)
        .where(PostLike.account_id == account_id)
    )
    # Order and paginate by Post.created_at DESC, Post.id DESC as documented.
    return _paginate_posts(db, statement, current_account.id, cursor, limit)


@post_router.get("/{post_id}", response_model=PostRead)
def get_post(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.read"))],
) -> PostRead:
    """Retrieve a single post by ID."""
    # Look up the post by primary key; returns None if not found.
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    # Hydrate via _build_post_reads so author info, counts, liked_by_me, and bookmarked_by_me match lists.
    return _build_post_reads(db, [post], current_account.id)[0]


@post_router.delete("/{post_id}", status_code=204)
def delete_post(
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.delete"))],
) -> None:
    """Delete a post."""
    # Fetch the target post first so missing post IDs return 404 before permission checks.
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    # Ownership / moderation check: allow deletion by the post author OR an ADMIN moderator.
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

    # Deleting the Post cascades in PostgreSQL to its comments (and replies), likes, and bookmarks.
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
