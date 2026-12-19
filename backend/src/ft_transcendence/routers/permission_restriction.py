from fastapi import APIRouter, HTTPException , status
from ft_transcendence.models.permission_restriction import (
    PermissionRestriction, 
    PermissionRestrictionCreate,
    PermissionRestrictionUpdate
)
from ft_transcendence.models.permission import Permission 
from ft_transcendence.models.account import Account
from ft_transcendence.dependencies import  CurrentAccountDep , SessionDep
from datetime import timedelta
from sqlmodel import select
from ft_transcendence.utils import time_now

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

    for permission_id in data.permission_ids:
        permission = db.get(Permission, permission_id)

        if permission is None:
            raise HTTPException(
                status_code=404,
                detail="Permission not found",
            )

    created_at = time_now()
    expires_at = created_at + timedelta(
        hours=data.duration_hours
    )

    permission_ids = set(data.permission_ids)

    for permission_id in permission_ids:
        restriction = PermissionRestriction(
            account_id=data.account_id,
            permission_id=permission_id,
            reason=data.reason,
            created_at=created_at,
            expires_at=expires_at,
        )

        db.add(restriction)

    db.commit()

@restriction_router.get("/{account_id}", response_model=list[PermissionRestriction])
def get_restrictions(
    account_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
):
    if current_account.role is None or current_account.role.name != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can view restrictions",
        )

    statement = select(PermissionRestriction).where(
        PermissionRestriction.account_id == account_id
    )

    restrictions = db.exec(statement).all()

    return restrictions

@restriction_router.patch( "/{restriction_id}", response_model=PermissionRestriction,)
def update_restriction(
    restriction_id: int,
    data: PermissionRestrictionUpdate,
    current_account: CurrentAccountDep,
    db: SessionDep,
):
    if current_account.role is None or current_account.role.name != "ADMIN":
        raise HTTPException(
            status_code=403,
            detail="Permission denied",
        )

    restriction = db.get(PermissionRestriction, restriction_id)

    if restriction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restriction not found",
        )

    if restriction.lifted_at is not None or restriction.expires_at <= time_now():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Restriction is no longer active",
        )

    restriction.expires_at = restriction.created_at + timedelta(
        hours=data.duration_hours 
    )

    db.add(restriction) 
    db.commit()
    db.refresh(restriction)

    return restriction

@restriction_router.delete("/{restriction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_restriction(
    restriction_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
):
    if current_account.role is None or current_account.role.name != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can delete restrictions",
        )

    restriction = db.get(PermissionRestriction, restriction_id)

    if restriction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restriction not found",
        )

    db.delete(restriction)
    db.commit()