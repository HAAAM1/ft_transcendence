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
    ├── analytics/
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

## User activity analytics

GET /analytics/me returns activity for the account signed in with the current session. It does not accept an account ID.

First sign in with POST /sessions. The response sets the session_id cookie. Send that cookie with the analytics request:

    curl -b "session_id=<your-session-token>" http://127.0.0.1:8000/analytics/me

The response covers the last 7 days, including today:

    {
      "summary": {
        "posts_created": 2,
        "likes_given": 2,
        "comments_written": 1,
        "total_activities": 5,
        "profile_visits_received": 4
      },
      "daily_activity": [
        {
          "date": "2026-12-16",
          "posts": 0,
          "likes": 0,
          "comments": 0,
          "total": 0,
          "profile_visits": 1
        },
        {
          "date": "2026-12-17",
          "posts": 1,
          "likes": 0,
          "comments": 0,
          "total": 1,
          "profile_visits": 0
        },
        {
          "date": "2026-12-18",
          "posts": 0,
          "likes": 1,
          "comments": 0,
          "total": 1,
          "profile_visits": 2
        },
        {
          "date": "2026-12-19",
          "posts": 0,
          "likes": 0,
          "comments": 1,
          "total": 1,
          "profile_visits": 0
        },
        {
          "date": "2026-12-20",
          "posts": 1,
          "likes": 1,
          "comments": 0,
          "total": 2,
          "profile_visits": 0
        },
        {
          "date": "2026-12-21",
          "posts": 0,
          "likes": 0,
          "comments": 0,
          "total": 0,
          "profile_visits": 0
        },
        {
          "date": "2026-12-22",
          "posts": 0,
          "likes": 0,
          "comments": 0,
          "total": 0,
          "profile_visits": 1
        }
      ],
      "insights": {
        "most_active_day": "2026-12-20",
        "most_frequent_activity": "posts",
        "active_days": 4
      }
    }

| Response field | Meaning |
|---|---|
| summary.posts_created | Number of posts created during the 7-day period. |
| summary.likes_given | Number of likes given during the period. |
| summary.comments_written | Number of comments written during the period. |
| summary.total_activities | Posts, likes, and comments added together. |
| summary.profile_visits_received | Profile visits received, counted separately from activities. |
| daily_activity | A list with one item for each of the 7 dates. |
| daily_activity[].date | The date for that item. |
| daily_activity[].posts | Posts created on that date. |
| daily_activity[].likes | Likes given on that date. |
| daily_activity[].comments | Comments written on that date. |
| daily_activity[].total | Posts, likes, and comments added for that date. Profile visits are excluded. |
| daily_activity[].profile_visits | Profile visits received on that date. |
| insights.most_active_day | The date with the most posts, likes, and comments; null if there were none. |
| insights.most_frequent_activity | The most common of posts, likes, or comments; null if there were none. |
| insights.active_days | Number of dates with at least one post, like, or comment. |

| Status | Meaning |
|---|---|
| 200 OK | Analytics returned for the signed-in account. |
| 401 Unauthorized | The session cookie is missing, invalid, or expired. |

## Public API

The versioned Posts API uses API keys in the `X-API-Key` header. In `/docs`, create a key with `POST /api-keys` while signed in, then click **Authorize** and paste the returned key. The raw key is returned only once; the database stores its SHA-256 hash. Use `DELETE /api-keys/{key_id}` while signed in to revoke a key.

Each key acts as the account that created it and cannot exceed that account's Society roles or permissions. Private societies are only listed to members by the key-authenticated API. SlowAPI applies a shared limit of 60 requests per key per minute across the public API endpoints. Its in-memory storage resets when the API process restarts and is not shared across multiple workers.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/posts` | List the key owner's posts |
| `GET` | `/api/v1/posts/{post_id}` | Read one of the key owner's posts |
| `POST` | `/api/v1/posts` | Create a post for the key owner's account |
| `PUT` | `/api/v1/posts/{post_id}` | Replace a post's content |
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
| `PUT` | `/api/v1/societies/{society_id}/posts/{post_id}` | Edit a society post |
| `DELETE` | `/api/v1/societies/{society_id}/posts/{post_id}` | Delete a society post |
