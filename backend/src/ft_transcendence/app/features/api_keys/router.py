from typing import Annotated

from fastapi import APIRouter, Path, Response, status

from ft_transcendence.app.common.types import TrimmedStr
from ft_transcendence.app.core.dependencies import CurrentAccountDep, SessionDep
from ft_transcendence.app.features.api_keys.schema import (
    APIKeyCreate,
    APIKeyCreated,
    APIKeyRead,
)
from ft_transcendence.app.features.api_keys.service import (
    create_api_key,
    list_api_keys,
    revoke_api_key,
    revoke_api_key_by_name,
)

api_key_router = APIRouter(prefix="/api-keys", tags=["API keys"])


@api_key_router.get("", response_model=list[APIKeyRead])
def list_api_keys_route(
    account: CurrentAccountDep,
    db: SessionDep,
) -> list[APIKeyRead]:
    """List your active API keys without exposing the secret token values."""
    return list_api_keys(db, account.id)


@api_key_router.post(
    "",
    response_model=APIKeyCreated,
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "API key name already exists or key limit reached"}},
)
def create_api_key_route(
    payload: APIKeyCreate,
    account: CurrentAccountDep,
    db: SessionDep,
) -> APIKeyCreated:
    """Create a new API key with a unique name (max 10 per account)."""
    return create_api_key(db, account.id, payload)


@api_key_router.delete("/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_api_key_route(
    key_id: int,
    account: CurrentAccountDep,
    db: SessionDep,
) -> Response:
    """Revoke one of your API keys by its numeric ID."""
    revoke_api_key(db, account.id, key_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@api_key_router.delete("/name/{name}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_api_key_by_name_route(
    name: Annotated[TrimmedStr, Path(min_length=1, max_length=50)],
    account: CurrentAccountDep,
    db: SessionDep,
) -> Response:
    """Revoke one of your API keys by its unique name."""
    revoke_api_key_by_name(db, account.id, name)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
