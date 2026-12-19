from sqlmodel import Session, select

from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.authorization.model import Permission
from ft_transcendence.app.features.authorization.model import RolePermission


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
