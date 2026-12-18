from sqlmodel import Session, select , col

from ft_transcendence.models.account import Account
from ft_transcendence.models.permission import Permission
from ft_transcendence.models.permission_restriction import PermissionRestriction
from ft_transcendence.dependencies import time_now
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

    permissions = set(db.exec(statement).all())

    restriction_statement = (
        select(Permission.name)
        .join(
            PermissionRestriction,
            Permission.id == PermissionRestriction.permission_id,
        )
        .where(
            PermissionRestriction.account_id == account.id,
            PermissionRestriction.expires_at > time_now(),
            PermissionRestriction.lifted_at == None
        )
    )

    restricted_permissions = set(
        db.exec(restriction_statement).all()
    )

    return permissions - restricted_permissions
