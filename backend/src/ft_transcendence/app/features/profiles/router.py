from typing import Annotated

from fastapi import APIRouter, File, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlmodel import select, or_, and_, func

from ft_transcendence.app.common.types import TrimmedStr
from ft_transcendence.app.core.dependencies import CurrentAccountDep, SessionDep
from ft_transcendence.app.features.profiles.model import Profile
from ft_transcendence.app.features.analytics.service import record_profile_visit
from ft_transcendence.app.features.friends.model import Friendship, FriendshipStatus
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

    if current_account.id != profile.account_id:
        record_profile_visit(
            db,
            visitor_id=current_account.id,
            profile_id=profile.account_id,
        )

    friendship_statement = select(Friendship).where(
        or_(
            and_(
                Friendship.requester_id == current_account.id,
                Friendship.addressee_id == account_id,
            ),
            and_(
                Friendship.requester_id == account_id,
                Friendship.addressee_id == current_account.id,
            ),
        )
    )

    friendship = db.exec(friendship_statement).first()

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

    return ProfileRead(
        account_id=profile.account_id,
        display_name=profile.display_name,
        avatar_url=profile.avatar_url,
        bio=profile.bio,
        friendship_status=friendship.status if friendship else None,
        friendship_direction=friendship_direction,
        friends_count=friends_count  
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
        if attachment is None:
            profile.avatar = UploadedFile(path=destination.name)
        else:
            attachment.path = destination.name
            attachment.deleted = False
        db.commit()
    except Exception:
        db.rollback()
        destination.unlink(missing_ok=True)
        raise
    return ProfileRead.model_validate(profile)


@profile_router.get("/avatar", response_class=FileResponse)
def get_avatar(account_id: int, db: SessionDep) -> FileResponse:
    profile = db.get(Profile, account_id)
    if profile is None or profile.avatar is None or profile.avatar.deleted:
        raise HTTPException(404, "Avatar not found")
    return FileResponse(AVATAR_DIR / profile.avatar.path, media_type="image/png")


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
