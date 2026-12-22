from typing import Annotated

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader

from ft_transcendence.app.common.permissions import get_account_permissions
from ft_transcendence.app.core.dependencies import SessionDep
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.api_keys.model import APIKey
from ft_transcendence.app.features.api_keys.service import authenticate_api_key

api_key_header = APIKeyHeader(name="X-API-Key", scheme_name="APIKey", auto_error=False)


def get_api_key(
    raw_key: Annotated[str | None, Security(api_key_header)],
    db: SessionDep,
) -> APIKey:
    return authenticate_api_key(db, raw_key)


APIKeyDep = Annotated[APIKey, Depends(get_api_key)]


def get_api_key_account(api_key: APIKeyDep, db: SessionDep) -> Account:
    account = db.get(Account, api_key.account_id)
    if account is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key account no longer exists",
        )
    return account


APIKeyAccountDep = Annotated[Account, Depends(get_api_key_account)]


def require_api_key_permission(permission: str):
    def permission_checker(account: APIKeyAccountDep, db: SessionDep) -> None:
        if permission not in get_account_permissions(account, db):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied",
            )

    return permission_checker


APIKeyPostsReadPermissionDep = Annotated[
    None,
    Depends(require_api_key_permission("posts.read")),
]
APIKeyPostsCreatePermissionDep = Annotated[
    None,
    Depends(require_api_key_permission("posts.create")),
]
APIKeyPostsDeletePermissionDep = Annotated[
    None,
    Depends(require_api_key_permission("posts.delete")),
]
APIKeySocietiesReadPermissionDep = Annotated[
    None,
    Depends(require_api_key_permission("societies.read")),
]
APIKeySocietiesCreatePermissionDep = Annotated[
    None,
    Depends(require_api_key_permission("societies.create")),
]
APIKeySocietiesUpdatePermissionDep = Annotated[
    None,
    Depends(require_api_key_permission("societies.update")),
]
APIKeySocietiesDeletePermissionDep = Annotated[
    None,
    Depends(require_api_key_permission("societies.delete")),
]
