from collections import defaultdict, deque
from threading import Lock
from time import monotonic

from fastapi import HTTPException, status

RATE_LIMIT = 60
WINDOW_SECONDS = 60
_requests: dict[int, deque[float]] = defaultdict(deque)
_lock = Lock()


def enforce_api_key_rate_limit(api_key_id: int) -> None:
    now = monotonic()
    cutoff = now - WINDOW_SECONDS
    with _lock:
        requests = _requests[api_key_id]
        while requests and requests[0] <= cutoff:
            requests.popleft()
        if len(requests) >= RATE_LIMIT:
            retry_after = max(1, int(WINDOW_SECONDS - (now - requests[0])))
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded: {RATE_LIMIT} requests per minute",
                headers={"Retry-After": str(retry_after)},
            )
        requests.append(now)
