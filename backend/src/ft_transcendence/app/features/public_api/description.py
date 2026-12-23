from typing import Any

PUBLIC_API_TITLE = "Echos Public API"
PUBLIC_API_VERSION = "1.0.0"

PUBLIC_API_DESCRIPTION = """
Use the same **Echos API key** to manage your regular posts and interact with Secret Societies.

### Regular posts
You can publish posts directly to your Echos profile without joining a society.

- Publish a post with `POST /api/v1/posts`
- List your posts with `GET /api/v1/posts`
- Read or delete one of your posts with `GET` or `DELETE` on `/api/v1/posts/{post_id}`

### Secret Societies
Societies are available exclusively through the Echos Public API.

- Discover public societies or create a private **Secret Society** (`is_public: false`)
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
