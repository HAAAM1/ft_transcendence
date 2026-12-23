from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, File, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlmodel import func, or_, select

from ft_transcendence.app.common.types import TrimmedStr
from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.core.dependencies import CurrentAccountDep, SessionDep
from ft_transcendence.app.features.friends.model import Friendship, FriendshipStatus
from ft_transcendence.app.features.friends.repository import get_between_accounts
from ft_transcendence.app.features.messages.repository import get_conversation
from ft_transcendence.app.features.notifications.model import Notification
from ft_transcendence.app.features.notifications.service import notify
from ft_transcendence.app.features.likes.model import PostLike
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.profiles.model import Profile
from ft_transcendence.app.features.profiles.schema import (
    PaginatedProfiles,
    ProfileRead,
    ProfileUpdate,
)
from ft_transcendence.app.features.uploads.model import UploadedFile
from ft_transcendence.app.features.uploads.service import AVATAR_DIR, save_avatar

profile_router = APIRouter(prefix="/accounts/{account_id}/profiles", tags=["profiles"])


@profile_router.get("", response_model=ProfileRead)
def get_profile(
    account_id: int,
    current_account : CurrentAccountDep,
    db: SessionDep
) -> ProfileRead:
    """Retrieve the profile for an account."""

    statement = select(Profile).where(Profile.account_id == account_id)

    profile = db.exec(statement).first()
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Profile not found"
        )

    friendship = get_between_accounts(db, current_account.id, account_id)
    first_id, second_id = sorted((current_account.id, account_id))
    conversation = get_conversation(db, first_id, second_id)

    friendship_direction = None

    if friendship is not None and friendship.status == FriendshipStatus.pending:
        if friendship.requester_id == current_account.id:
            friendship_direction = "sent"
        else:
            friendship_direction = "received"

    friends_count = db.exec(
        select(func.count(Friendship.id)).where(
            or_(
                Friendship.requester_id == account_id,
                Friendship.addressee_id == account_id,
            ),
            Friendship.status == FriendshipStatus.accepted,
        )
    ).one()

    visit_count = None
    post_likes_count = None
    post_comments_count = None
    if current_account.id == account_id:
        visit_count = db.exec(
            select(func.count(Notification.id)).where(
                Notification.user_id == account_id,
                Notification.type == "profile_visit",
            )
        ).one()
        post_likes_count = db.exec(
            select(func.count(PostLike.id))
            .join(Post, PostLike.post_id == Post.id)
            .where(Post.account_id == account_id, Post.parent_id.is_(None))
        ).one()
        post_comments_count = db.exec(
            select(func.count(Post.id))
            .where(
                Post.parent_id.in_(
                    select(Post.id).where(
                        Post.account_id == account_id,
                        Post.parent_id.is_(None),
                    )
                )
            )
        ).one()

    return ProfileRead(
        account_id=profile.account_id,
        display_name=profile.display_name,
        avatar_url=profile.avatar_url,
        bio=profile.bio,
        friendship_id=friendship.id if friendship else None,
        friendship_status=friendship.status if friendship else None,
        friendship_direction=friendship_direction,
        friends_count=friends_count,
        visit_count=visit_count,
        post_likes_count=post_likes_count,
        post_comments_count=post_comments_count,
        conversation_id=conversation.id if conversation else None,
    )


@profile_router.post("/visits", status_code=204)
def record_profile_visit(
    account_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
) -> None:
    if current_account.id == account_id:
        return

    # Serialize visits to the same profile so two tabs cannot record duplicates.
    if db.get(Profile, account_id, with_for_update=True) is None:
        raise HTTPException(status_code=404, detail="Profile not found")

    recent_visit = db.exec(
        select(Notification.id).where(
            Notification.user_id == account_id,
            Notification.actor_id == current_account.id,
            Notification.type == "profile_visit",
            Notification.creation_date >= time_now() - timedelta(days=1),
        ).limit(1)
    ).first()
    if recent_visit is None:
        notify(
            db, account_id, "profile_visit",
            current_account.profile.display_name, "Visited your profile.",
            actor_id=current_account.id,
        )


@profile_router.patch("", response_model=ProfileRead)
def update_profile(
    account_id: int,
    profile: ProfileUpdate,
    current_account: CurrentAccountDep,
    db: SessionDep,
) -> ProfileRead:
    """Update the profile for an account."""
    if current_account.id != account_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own profile",
        )

    statement = select(Profile).where(
        Profile.account_id == account_id,
    )

    existing_profile = db.exec(statement).first()

    if existing_profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    profile_data = profile.model_dump(exclude_unset=True)

    if "display_name" in profile_data:
        existing_profile.display_name = profile_data["display_name"]

    if "bio" in profile_data:
        existing_profile.bio = profile_data["bio"]

    db.commit()

    return existing_profile


@profile_router.put("/avatar", response_model=ProfileRead)
def update_avatar(
    db: SessionDep,
    account_id: int,
    current_account: CurrentAccountDep,
    avatar: Annotated[UploadFile, File(description="Profile image upload")],
) -> ProfileRead:
    """Replace the profile avatar for an account."""
    if current_account.id != account_id:
        raise HTTPException(403, "You can only update your own avatar")
    profile = db.get(Profile, account_id, with_for_update=True)
    if profile is None:
        raise HTTPException(404, "Profile not found")

    attachment = profile.avatar
    destination = save_avatar(avatar)
    try:
        if attachment is not None:
            attachment.deleted = True
            profile.avatar = None
            db.flush()  # Release the unique profile_id before inserting the new avatar.
        profile.avatar = UploadedFile(path=destination.name)
        db.commit()
    except Exception:
        db.rollback()
        destination.unlink(missing_ok=True)
        raise
    return ProfileRead.model_validate(profile)


@profile_router.get("/avatar", response_class=FileResponse)
def get_avatar(
    account_id: int,
    db: SessionDep,
    _: CurrentAccountDep,
) -> FileResponse:
    """Stream a user's avatar image. Requires an authenticated session."""
    profile = db.get(Profile, account_id)
    if profile is None or profile.avatar is None or profile.avatar.deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avatar not found",
        )
    path = AVATAR_DIR / profile.avatar.path
    if not path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avatar not found",
        )
    return FileResponse(
        path,
        media_type="image/png",
        headers={"Cache-Control": "private, no-store"},
    )


search_profile_router = APIRouter(prefix="/profiles", tags=["profiles"])


@search_profile_router.get("", response_model=PaginatedProfiles)
def search_profiles(
    db: SessionDep,
    q: Annotated[TrimmedStr, Query(min_length=1)],
    cursor: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedProfiles:
    """Search profiles by display name across all accounts."""

    statement = select(Profile).where(
        Profile.display_name.icontains(q, autoescape=True)
    )

    statement = statement.offset(cursor).limit(limit + 1)
    profiles = db.exec(statement).all()

    return PaginatedProfiles(
        profiles=profiles[0:limit],
        cursor=(cursor + limit) if len(profiles) > limit else None,
        limit=limit,
    )
