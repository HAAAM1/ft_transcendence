from fastapi.responses import FileResponse
from typing import Annotated
from sqlmodel import Session, select, func
from ft_transcendence.dependencies import SessionDep, require_permission , CurrentAccountDep
from fastapi import APIRouter, File, Query, UploadFile, HTTPException, status, Depends

from ft_transcendence.app.features.profiles.schema import PaginatedProfiles, ProfileCreate, ProfileRead, ProfileUpdate
from ft_transcendence.app.features.profiles.model import Profile

from ft_transcendence.app.common.types import TrimmedStr
from ft_transcendence.app.core.dependencies import get_db

profile_router = APIRouter(prefix="/accounts/{account_id}/profiles", tags=["profiles"])


@profile_router.get("", response_model=ProfileRead)
def get_profile(
    account_id: int,
    db: Session = Depends(get_db)
) -> ProfileRead:
    """Retrieve the profile for an account."""

    statement = select(Profile).where(
        Profile.account_id == account_id
    )

    profile = db.exec(statement).first()
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )
    return profile

@profile_router.patch("", response_model=ProfileRead)
def update_profile(
    account_id: int,
    profile: ProfileUpdate,
    current_account: CurrentAccountDep,
    db : SessionDep
) -> ProfileRead:
    """Update the profile for an account."""
    if current_account.id != account_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own profile",
        )
    
    statement =  select(Profile).where(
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
    

from ft_transcendence.utils.fileupload import AVATAR_DIR, save_avatar
from ft_transcendence.models.uploadedFile import UploadedFile

@profile_router.put("/avatar", response_model=ProfileRead)
def update_avatar(
    db : SessionDep,
    db : SessionDep,
    account_id: int,
    current_account:CurrentAccountDep,
    current_account:CurrentAccountDep,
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
            profile.avatar = UploadedFile(owner=account_id, path=destination.name)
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
    if current_account.id != account_id:
        raise HTTPException(403, "You can only update your own avatar")
    profile = db.get(Profile, account_id, with_for_update=True)
    if profile is None:
        raise HTTPException(404, "Profile not found")

    attachment = profile.avatar
    destination = save_avatar(avatar)
    try:
        if attachment is None:
            profile.avatar = UploadedFile(owner=account_id, path=destination.name)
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
    q:  Annotated[TrimmedStr, Query(min_length=1)],
    cursor: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedProfiles:
    """Search profiles by display name across all accounts."""
    
    statement  = select(Profile).where(
        Profile.display_name.icontains(q,autoescape=True))


    statement = statement.offset(cursor).limit(limit + 1)
    profiles = db.exec(statement).all()

    return PaginatedProfiles(
        profiles=profiles[0:limit],
        cursor= (cursor + limit) if len(profiles) > limit else None,
        limit=limit
    )
