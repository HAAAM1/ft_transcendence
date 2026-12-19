from typing import Annotated

from fastapi import Depends, Security
from fastapi.security import APIKeyHeader

from ft_transcendence.app.core.dependencies import SessionDep
from ft_transcendence.app.features.api_keys.model import APIKey
from ft_transcendence.app.features.api_keys.service import authenticate_api_key

api_key_header = APIKeyHeader(name="X-API-Key", scheme_name="APIKey", auto_error=False)


def get_api_key(
    raw_key: Annotated[str | None, Security(api_key_header)],
    db: SessionDep,
) -> APIKey:
    return authenticate_api_key(db, raw_key)


APIKeyDep = Annotated[APIKey, Depends(get_api_key)]
