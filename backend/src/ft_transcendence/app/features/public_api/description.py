from typing import Any

PUBLIC_API_TITLE = "Public API"
PUBLIC_API_VERSION = "1.0.0"

PUBLIC_API_DESCRIPTION = """
Versioned Public API Feature.

### Secret Societies (API-Only Feature)
Societies are **not** implemented in the frontend UI — they are designed as **Secret Societies** that you discover, create, and interact with exclusively here through the Public API using your API key.

With an API key, you can:
- Discover public societies or create your own **Secret Society** (`is_public: false`) without needing the frontend
- Join public societies, add or remove members, and manage moderator/owner roles
- Publish, read, and delete posts inside your societies

### Authentication
Pass an active API key in the **`X-API-Key`** request header.
While signed in, create a uniquely named key via `POST /api-keys` (up to 10 active keys per account), list keys via `GET /api-keys`, and revoke one anytime by ID (`DELETE /api-keys/{key_id}`) or by name (`DELETE /api-keys/name/{name}`).
Each key acts as its owning account and respects that account's permissions and society roles.

### Rate Limiting
All `/api/v1/*` endpoints share a rate limit of **60 requests per minute** per API key (`429 Too Many Requests` when exceeded).
""".strip()

COMMON_RESPONSES: dict[int | str, dict[str, Any]] = {
    401: {"description": "Missing or invalid X-API-Key header"},
    403: {"description": "Insufficient permissions or society role"},
    404: {"description": "Requested resource not found"},
    429: {"description": "Rate limit exceeded (60 requests/minute per API key)"},
}
