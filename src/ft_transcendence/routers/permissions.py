from fastapi import APIRouter, Depends
from ft_transcendence.utils.permissions import get_current_account_permissions

permission_router = APIRouter(
    prefix="/permissions",
    tags=["permissions"],
)


@permission_router.get("/me")
def read_my_permissions(
    permissions: set[str] = Depends(get_current_account_permissions),
) -> dict[str, list[str]]:
    return {"permissions": sorted(permissions)}