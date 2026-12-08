from typing import Annotated

from fastapi import APIRouter, File, Query, UploadFile

from ft_transcendence.models.profile import (
    PaginatedProfiles,
    ProfileCreate,
    ProfileRead,
    ProfileUpdate,
)
from ft_transcendence.types import TrimmedStr

profile_router = APIRouter(prefix="/accounts/{account_id}/profile", tags=["profiles"])


@profile_router.get("", response_model=ProfileRead)
def get_profile(account_id: int) -> ProfileRead:
    """Retrieve the profile for an account."""
    pass


@profile_router.patch("", response_model=ProfileRead)
def update_profile(account_id: int, profile: ProfileUpdate) -> ProfileRead:
    """Update the profile for an account."""
    pass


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
    q: TrimmedStr | None = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedProfiles:
    """Search profiles by display name across all accounts."""
    pass
