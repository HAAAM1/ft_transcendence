from typing import Annotated
from sqlmodel import Session, select, func
from ft_transcendence.dependencies import SessionDep, require_permission , CurrentAccountDep
from fastapi import APIRouter, File, Query, UploadFile, HTTPException, status, Depends

from ft_transcendence.models.profile import (
    PaginatedProfiles,
    ProfileCreate,
    ProfileRead,
    ProfileUpdate,
    Profile
)

from ft_transcendence.types import TrimmedStr
from ft_transcendence.dependencies import get_db

profile_router = APIRouter(prefix="/accounts/{account_id}/profile", tags=["profiles"])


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
    _: Annotated[str, Depends(require_permission("profile.update"))],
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
    


@profile_router.put("/avatar", response_model=ProfileRead)
def update_avatar(
    account_id: int,
    avatar: Annotated[UploadFile, File(description="Profile image upload")],
) -> ProfileRead:
    """Replace the profile avatar for an account."""
    pass


search_router = APIRouter(prefix="/profiles", tags=["profiles"])


@search_router.get("", response_model=PaginatedProfiles)
def search_profiles(
    db: SessionDep,
    q: TrimmedStr | None = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedProfiles:
    """Search profiles by display name across all accounts."""
    statement  = select(Profile)
    
    if q:
        statement = statement.where(
            Profile.display_name.ilike(f"%{q}%")
        )

    count_statement = select(func.count()).select_from(statement.subquery())
    total =  db.exec(count_statement).one()

    statement = statement.offset(offset).limit(limit)
    profiles = db.exec(statement).all()

    return PaginatedProfiles(
        profiles=profiles,
        total=total,
        offset=offset,
        limit=limit
    )
