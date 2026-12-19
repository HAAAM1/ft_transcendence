from typing import Annotated

from fastapi import APIRouter, Depends

from ft_transcendence.app.core.dependencies import get_current_account_permissions

permission_router = APIRouter(
    prefix="/permissions",
    tags=["permissions"],
)


@permission_router.get("/me")
def read_my_permissions(
    permissions: Annotated[
        set[str],
        Depends(get_current_account_permissions),
    ],
) -> dict[str, list[str]]:
    return {"permissions": sorted(permissions)}
