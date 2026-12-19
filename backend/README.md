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

The feed exposes `GET /feed/friends` and `GET /feed/trending`. Trending gives one point per like and two per comment from the last 48 hours, then ranks by newest post. `GET /posts/liked` belongs to the likes feature because it lists the current user's liked posts rather than composing a feed.

`features/registry.py` imports all ORM models before table creation. The application startup creates SQLModel tables and bootstraps the authorization roles and permissions.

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

The versioned Posts API uses API keys in the `X-API-Key` header. In `/docs`, create a key with `POST /api-keys` while signed in, then click **Authorize** and paste the returned key. The raw key is returned only once; the database stores its SHA-256 hash. Use `DELETE /api-keys/{key_id}` while signed in to revoke a key.

Each key can access only posts owned by the account that created it. SlowAPI applies a shared limit of 60 requests per key per minute across the five Posts endpoints. Its in-memory storage resets when the API process restarts and is not shared across multiple workers.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/posts` | List the key owner's posts |
| `GET` | `/api/v1/posts/{post_id}` | Read one of the key owner's posts |
| `POST` | `/api/v1/posts` | Create a post for the key owner's account |
| `PUT` | `/api/v1/posts/{post_id}` | Replace a post's content |
| `DELETE` | `/api/v1/posts/{post_id}` | Delete one of the key owner's posts |
