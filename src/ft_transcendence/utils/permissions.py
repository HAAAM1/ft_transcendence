from sqlmodel import Session, select
from fastapi import Depends, HTTPException, status

from ft_transcendence.database import get_db
from ft_transcendence.utils.security import get_current_account
from ft_transcendence.models.account import Account
from ft_transcendence.models.permission import Permission
from ft_transcendence.models.role_permission import RolePermission


def get_account_permissions(
    account: Account,
    db: Session,
) -> set[str]:
    
    if account.role_id is None:
        return set()
    
    statement = (
        select(Permission.name)
        .join(
            RolePermission,
            Permission.id == RolePermission.permission_id,
        )
        .where(RolePermission.role_id == account.role_id)
    )

    return set(db.exec(statement).all())

def get_current_account_permissions(
    account: Account = Depends(get_current_account),
    db: Session = Depends(get_db),
) -> set[str]:
    return get_account_permissions(account, db)

def require_permission(permission: str):
    def permission_checker(
        permissions: set[str] = Depends(get_current_account_permissions),
    ) -> None:
        if permission not in permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied",
            )

    return permission_checker