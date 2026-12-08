from fastapi import APIRouter

from ft_transcendence.dependencies import CurrentAccountDep
from ft_transcendence.models.auth import AuthStatusRead


auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.get("/status", response_model=AuthStatusRead)
def read_auth_status(currentAccount:CurrentAccountDep) -> AuthStatusRead:
    """Return the authentication status, account ID, and role."""
    pass
