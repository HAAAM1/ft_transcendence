from fastapi import APIRouter, HTTPException , status
from ft_transcendence.models.permission_restriction import PermissionRestriction, PermissionRestrictionCreate
from ft_transcendence.models.account import Account
from ft_transcendence.dependencies import  CurrentAccountDep , SessionDep

restriction_router = APIRouter(
    prefix="/restrictions",
    tags=["restrictions"],
)


@restriction_router.post("", status_code=201)
def create_restriction(
    data: PermissionRestrictionCreate,
    current_account: CurrentAccountDep,
    db: SessionDep,
):
    if current_account.role is None or current_account.role.name != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can create restrictions",
        )

    account = db.get(Account, data.account_id)

    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )
    