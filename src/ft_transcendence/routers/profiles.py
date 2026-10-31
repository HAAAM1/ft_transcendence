from fastapi import APIRouter

from ft_transcendence.models.profile import ProfileCreate, ProfileRead, ProfileUpdate


router = APIRouter(prefix="/accounts/{account_id}/profile", tags=["profiles"])


@router.post("", response_model=ProfileRead, status_code=201)
def create_profile(account_id: str, profile: ProfileCreate) -> ProfileRead:
    """Create a profile for an account."""
    pass


@router.get("", response_model=ProfileRead)
def get_profile(account_id: str) -> ProfileRead:
    """Retrieve the profile for an account."""
    pass


@router.patch("", response_model=ProfileRead)
def update_profile(account_id: str, profile: ProfileUpdate) -> ProfileRead:
    """Update the profile for an account."""
    pass


search_router = APIRouter(prefix="/profiles", tags=["profiles"])


@search_router.get("", response_model=list[ProfileRead])
def search_profiles(
    q: str | None = None,
    firstname: str | None = None,
    lastname: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[ProfileRead]:
    """Search profiles across all accounts."""
    pass
