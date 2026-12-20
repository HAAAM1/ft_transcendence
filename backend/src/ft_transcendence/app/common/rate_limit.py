"""We must use Redis in production to share rate-limit state across workers."""

from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address

from ft_transcendence.app.core.security import hash_token


def get_rate_limit_key(request: Request) -> str:
    api_key = request.headers.get("X-API-Key")
    if api_key:
        return hash_token(api_key)
    return get_remote_address(request)

limiter = Limiter(
    key_func=get_rate_limit_key,
    storage_uri="memory://",
)
