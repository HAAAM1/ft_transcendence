from fastapi import APIRouter, File, Query, UploadFile

from ft_transcendence.models.profile import (
    ProfileCreate,
    ProfileRead,
    ProfileUpdate,
    PaginatedProfiles,
)


profile_router = APIRouter(prefix="/accounts/{account_id}/profile", tags=["profiles"])


@profile_router.post("", response_model=ProfileRead, status_code=201)
def create_profile(account_id: str, profile: ProfileCreate) -> ProfileRead:
    """Create a profile for an account."""
    pass


@profile_router.get("", response_model=ProfileRead)
def get_profile(account_id: str) -> ProfileRead:
    """Retrieve the profile for an account."""
    pass


@profile_router.patch("", response_model=ProfileRead)
def update_profile(account_id: str, profile: ProfileUpdate) -> ProfileRead:
    """Update the profile for an account."""
    pass


@profile_router.put("/avatar", response_model=ProfileRead)
def update_avatar(
    account_id: str,
    avatar: UploadFile = File(description="Profile image upload"),
) -> ProfileRead:
    """Replace the profile avatar for an account."""
    pass


search_router = APIRouter(prefix="/profiles", tags=["profiles"])


@search_router.get("", response_model=PaginatedProfiles)
def search_profiles(
    q: str | None = None,
    firstname: str | None = None,
    lastname: str | None = None,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
) -> PaginatedProfiles:
    """Search profiles across all accounts."""
    pass
