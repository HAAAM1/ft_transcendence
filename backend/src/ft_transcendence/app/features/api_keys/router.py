from fastapi import APIRouter, Response, status

from ft_transcendence.app.core.dependencies import CurrentAccountDep, SessionDep
from ft_transcendence.app.features.api_keys.schema import APIKeyCreate, APIKeyCreated, APIKeyRead
from ft_transcendence.app.features.api_keys import repository
from ft_transcendence.app.features.api_keys.service import create_api_key, revoke_api_key

api_key_router = APIRouter(prefix="/api-keys", tags=["API keys"])


@api_key_router.get("", response_model=list[APIKeyRead])
def list_api_keys_route(account: CurrentAccountDep, db: SessionDep) -> list[APIKeyRead]:
    return repository.list_owned_keys(db, account.id)


@api_key_router.post("", response_model=APIKeyCreated, status_code=status.HTTP_201_CREATED)
def create_api_key_route(
    payload: APIKeyCreate,
    account: CurrentAccountDep,
    db: SessionDep,
) -> APIKeyCreated:
    return create_api_key(db, account.id, payload)


@api_key_router.delete("/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_api_key_route(
    key_id: int,
    account: CurrentAccountDep,
    db: SessionDep,
) -> Response:
    revoke_api_key(db, account.id, key_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
