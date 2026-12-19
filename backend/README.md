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
    └── replies/
```

Feature packages own their related router, schemas, ORM models, services, and repositories as applicable. Accounts and profiles are separate features; authorization owns roles and permissions. Bookmarks are separate from posts because they have their own endpoints, permissions, model, and response schema. Conversations and messages live together in the messaging feature.

The feed exposes `GET /feed/friends` and `GET /feed/trending`. Trending gives one point per like and two per comment from the last 48 hours, then ranks by newest post. `GET /posts/liked` belongs to the likes feature because it lists the current user's liked posts rather than composing a feed.

`features/registry.py` imports all ORM models before table creation. The application startup creates SQLModel tables and bootstraps the authorization roles and permissions.

## Run locally

Requirements: Python 3.14, `uv`, Docker, and Docker Compose.

1. Configure the database values in `backend/.env` using `.env.example` as a reference.
2. Start PostgreSQL from the repository root:

   ```sh
   docker compose up -d database
   ```

3. From `backend/`, install dependencies and run the API:

   ```sh
   uv sync
   uv run uvicorn ft_transcendence.app.main:app --reload
   ```

The API documentation is available at `/docs` while the server is running. Stop PostgreSQL with `docker compose down` from the repository root.
