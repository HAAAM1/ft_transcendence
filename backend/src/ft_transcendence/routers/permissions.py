from typing import Annotated
from sqlmodel import select
from ft_transcendence.models.permission import Permission
from fastapi import APIRouter, Depends , HTTPException

from ft_transcendence.dependencies import (
    get_current_account_permissions,
    SessionDep,
    CurrentAccountDep
)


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

@permission_router.get("", response_model=list[Permission])
def get_permissions(
    current_account: CurrentAccountDep,
    db: SessionDep,
):
    if current_account.role is None or current_account.role.name != "ADMIN":
        raise HTTPException(
            status_code=403,
            detail="Permission denied",
        )

    return db.exec(select(Permission)).all()
