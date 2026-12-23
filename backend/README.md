# Backend

FastAPI application for ft_transcendence. The code is organized under `src/ft_transcendence/app` by infrastructure and feature.

## Structure

```text
src/ft_transcendence/app/
├── main.py
├── core/                 # configuration, database, security, dependencies
├── common/               # shared pagination, permissions, types, utilities
└── features/
    ├── accounts/
    ├── auth/
    ├── authorization/
    ├── api_keys/
    ├── bookmarks/
    ├── comments/
    ├── events/
    ├── feed/
    ├── friends/
    ├── likes/
    ├── messages/
    ├── notifications/
    ├── posts/
    ├── profiles/
    ├── public_api/
    └── replies/
```

Feature packages own their related router, schemas, ORM models, services, and repositories as applicable. Accounts and profiles are separate features; authorization owns roles and permissions. Bookmarks are separate from posts because they have their own endpoints, permissions, model, and response schema. Conversations and messages live together in the messaging feature.

The feed exposes `GET /feed/friends` and `GET /feed/trending`. Trending gives one point per like, one per bookmark, and two per distinct commenter (across comments and nested replies) from the last 48 hours, then breaks ties by newest post. `GET /accounts/{account_id}/posts/liked` belongs to the likes feature because it lists an account's liked posts rather than composing a feed.

`features/registry.py` imports all ORM models before table creation. The application startup creates SQLModel tables and bootstraps the authorization roles and permissions.

## Upload cleanup

Compose starts `upload-worker` after the backend is healthy. It shares the backend's uploads volume and checks the database every 60 seconds for deleted or detached files. Failed removals stay queued for the next pass. Run `docker compose logs -f upload-worker` to inspect the worker.

For a host-only backend, run `uv run python -m ft_transcendence.app.features.uploads.cleanup` from `backend/` with the same database environment and working directory as the API.

## Sample data

With the local development stack running, run `make seed` from the repository root. It creates 100 standard users, from `demo001@example.com` through `demo100@example.com`, and skips existing addresses on reruns. The command prints login credentials for the first three accounts when it creates them. Each remaining account gets a randomly generated password.

Each demo account has five public posts and twelve accepted friends, including the other two logins for each of the three featured accounts. This gives each demo user's Following feed 60 posts on a fresh seed. Demo friends also like each post so it appears in Trending. Run `make seed` again to fill in missing demo activity and refresh reactions for the 48-hour Trending window.

## Run locally

Requirements: Python 3.14, `uv`, Docker, and Docker Compose.

1. From the repository root, create both environment files from their examples and set matching database credentials:

   ```sh
   cp .env.example .env
   cp backend/.env.example backend/.env
   ```
2. Start PostgreSQL from the repository root:

   ```sh
   docker compose up -d database
   ```

3. From `backend/`, install dependencies and run the API:

   ```sh
   uv sync
   uv run uvicorn ft_transcendence.app.main:app --reload
   ```

Open <http://127.0.0.1:8000/docs> to try the API. Create an account with `POST /accounts`, then create a session with `POST /sessions` using the same email and password. The session cookie is set by the response and can be used by authenticated endpoints from the docs.

Create a post, like it, or add comments, then try `GET /feed/trending`. You can also try `GET /feed/friends`, `GET /posts/liked`, and `GET /bookmarks`. Stop the API with Ctrl+C and stop PostgreSQL with `docker compose down` from the repository root.

## Public API

The versioned Public API has dedicated documentation scoped to `/api/v1/*`:

- Swagger UI: <http://127.0.0.1:8000/api/v1/docs>
- ReDoc: <http://127.0.0.1:8000/api/v1/redoc>
- OpenAPI JSON: <http://127.0.0.1:8000/api/v1/openapi.json>

It uses API keys in the `X-API-Key` header. In `/docs` or `/api/v1/docs`, create a uniquely named key with `POST /api-keys` (up to 10 active keys per account) while signed in, then click **Authorize** and paste the returned key. The raw key is returned only once; the database stores its SHA-256 hash. Use `GET /api-keys` to list your keys and `DELETE /api-keys/{key_id}` or `DELETE /api-keys/name/{name}` while signed in to revoke a key.

Because Societies (communities) are not exposed in the frontend UI, they work as **Secret Societies** managed directly through the Public API using your API key. Each key acts as the account that created it and cannot exceed that account's Society roles or permissions. Private societies are only listed to members by the key-authenticated API. SlowAPI applies a shared limit of 60 requests per key per minute across the public API endpoints. Its in-memory storage resets when the API process restarts and is not shared across multiple workers.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/posts` | List the key owner's posts |
| `GET` | `/api/v1/posts/{post_id}` | Read one of the key owner's posts |
| `POST` | `/api/v1/posts` | Create a post for the key owner's account |
| `DELETE` | `/api/v1/posts/{post_id}` | Delete one of the key owner's posts |

The same key can manage societies and their content:

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/societies` | Search public societies |
| `GET` | `/api/v1/me/societies` | List societies the account belongs to |
| `GET` | `/api/v1/societies/{society_id}` | Read a society the account can access |
| `POST` | `/api/v1/societies` | Create a society; the account becomes its owner |
| `PUT` | `/api/v1/societies/{society_id}` | Update a society according to the account's role |
| `DELETE` | `/api/v1/societies/{society_id}` | Delete a society as its owner or as a site admin |
| `GET` | `/api/v1/societies/{society_id}/members` | List society members |
| `POST` | `/api/v1/societies/{society_id}/join` | Join a public society |
| `DELETE` | `/api/v1/societies/{society_id}/membership` | Leave a society |
| `POST` | `/api/v1/societies/{society_id}/members` | Add a member as an owner or moderator |
| `PUT` | `/api/v1/societies/{society_id}/members/{account_id}` | Change a member's role or transfer ownership |
| `DELETE` | `/api/v1/societies/{society_id}/members/{account_id}` | Remove a member as an owner or moderator |
| `GET` | `/api/v1/societies/{society_id}/posts` | List society posts |
| `POST` | `/api/v1/societies/{society_id}/posts` | Publish a society post |
| `DELETE` | `/api/v1/societies/{society_id}/posts/{post_id}` | Delete a society post |
