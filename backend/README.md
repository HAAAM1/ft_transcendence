# Backend Router Integration

This branch, `integration/backend-router`, brings together the FastAPI backend for the ft_transcendence project. It contains the PostgreSQL/SQLModel data layer, account and session authentication, and API router modules for the social features. The current focus is account and friendship APIs; several other routers are still scaffolding.

This README describes what is in the branch and what is ready for the next contributor. It reflects the code as it stands now, including unfinished routes.

## What the branch contains

- **FastAPI application** in `src/ft_transcendence/main.py`, with routers registered and database initialization on application startup.
- **PostgreSQL database access** using SQLModel and SQLAlchemy. Table models are in `models/`; FastAPI dependency providers are centralized in `dependencies.py`.
- **Account management** with account creation, profile creation at signup, account reads and updates, password changes, and cursor-based account listing.
- **Session authentication** using password hashes, opaque session tokens in an HTTP-only cookie, hashed tokens in the database, and expiration checks.
- **Social and messaging models and router scaffolding** for profiles, posts, likes, comments, friendships, conversations, and messages.
- **Authorization bootstrap** that creates the `USER` and `ADMIN` roles and synchronizes their permissions when the API starts.
- **Local development setup** using `uv`, Docker Compose, and PostgreSQL.

## Recent work in this branch

Recent commits build out account registration and session authentication, add account operations and cursor-based account pagination, then extend the friendship API. Cursor decoding checks that timestamps include a timezone. The latest friendship work covers creating a request, listing accepted friendships, and listing received pending requests. The rest of the friendship lifecycle is still to be completed.

## Current API status

The app registers the accounts, profiles, sessions, and friendships routers in `main.py`. Registering a router makes its paths visible, but it does not mean every handler is implemented.

| Area | Current state |
|---|---|
| Accounts | Account create/read/update/delete and password-change handlers exist. Account list pagination uses a cursor. The email update handler needs an edge-case fix for requests with no email value. Review the access policy: list and individual account reads currently have no authentication dependency. |
| Sessions | Implemented login, current-session read/delete, list sessions, and delete one of the current account's sessions. Login sets the `session_id` cookie. |
| Friendships | Implemented sending a request, listing accepted friendships, and listing received pending requests. Sent requests, accepting, and deleting/rejecting a friendship are placeholders. |
| Profiles | Router is registered, but profile read/update/avatar handlers are placeholders. Profile search is also a placeholder and its router is not registered. |
| Posts, likes, comments, conversations, messages | Model and route definitions exist, but handlers are placeholders and these routers are commented out in `main.py`. |

### Implemented account endpoints

All paths below are relative to the API root.

| Method and path | Purpose |
|---|---|
| `POST /accounts` | Create an account and its profile. Passwords are stored as Argon2 hashes. |
| `GET /accounts/me` | Read the authenticated account. |
| `GET /accounts?cursor=…&limit=…` | List accounts, ordered by creation time and ID, with cursor pagination. `limit` is 1–100 and defaults to 10. |
| `GET /accounts/{account_id}` | Read one account. |
| `PATCH /accounts/{account_id}` | Update the authenticated account's email. |
| `DELETE /accounts/{account_id}` | Delete the authenticated account. |
| `PATCH /accounts/{account_id}/password` | Change the authenticated account's password after checking the old password. |

Account update/delete/password handlers check that the path account ID matches the authenticated account. Review the account read/list exposure before using this API beyond local development.

`PATCH /accounts/{account_id}` currently expects an email value: the handler uses its duplicate-email query even when the optional email field is `null` or omitted. Decide whether empty updates should be rejected or treated as no-ops, then guard the query and assignment accordingly.

### Implemented session endpoints

| Method and path | Purpose |
|---|---|
| `POST /sessions` | Log in with email and password; creates a session and sets the `session_id` cookie. |
| `GET /sessions/current` | Read the current session. |
| `DELETE /sessions/current` | Revoke the current session and clear its cookie. |
| `GET /sessions` | List unexpired sessions belonging to the authenticated account. |
| `DELETE /sessions/{session_id}` | Revoke one session belonging to the authenticated account. |

### Authentication status endpoint

| Method and path | Purpose |
|---|---|
| `GET /auth/status` | Placeholder: check whether the session cookie is valid and return the authenticated account ID and role. |

The cookie token is random. The database stores its SHA-256 hash rather than the raw token. `get_current_session` validates the cookie and expiry; `get_current_account` resolves the account from that session. The cookie is currently configured with `secure=False`, suitable for local HTTP development; review this setting for HTTPS deployment.

### Friendship API progress

| Method and path | Purpose and state |
|---|---|
| `POST /friendships` | Implemented: send a request to `addressee_id`; rejects missing accounts, self-requests, and an existing request/relationship in either direction. |
| `GET /friendships?cursor=…&limit=…` | Implemented: list accepted relationships involving the authenticated account, with cursor pagination. |
| `GET /friendships/requests/received?cursor=…&limit=…` | Implemented: list pending requests addressed to the authenticated account. |
| `GET /friendships/requests/sent` | Placeholder: handler has no implementation yet. |
| `POST /friendships/{friendship_id}/accept` | Placeholder: accepting a pending request is not implemented yet. |
| `DELETE /friendships/{friendship_id}` | Placeholder: reject, withdraw, or remove is not implemented yet. |

Friendship records use `pending` and `accepted` statuses. A database uniqueness index treats the account pair as unordered, so a second request in the reverse direction is also rejected. The model also prevents an account from requesting itself and cascades friendship deletion when an account is deleted.

## Data model overview

The tables below come from the SQLModel classes. Names in parentheses are the model class names.

| Table | Purpose |
|---|---|
| `accounts` (`Account`) | Login email, password hash, role reference, and account creation time. |
| `profiles` (`Profile`) | Display name and avatar URL; linked one-to-one with an account. |
| `role`, `permission`, `role_permission` | Roles and permissions, joined through a many-to-many association table. Startup seeds `USER` and `ADMIN` roles and their grants. |
| `sessions` (`AuthSession`) | Hashed login token, account, expiry, and optional IP/user-agent metadata. |
| `friendships` (`Friendship`) | Requester, addressee, pending/accepted status, and creation time. |
| `posts` (`Post`) | Account-authored post content and creation time. |
| `comments` (`Comment`) | Comment content, author account, and parent post. |
| `post_likes` (`PostLike`) | Account-to-post likes, with a unique pair to prevent duplicate likes. |
| `conversations` (`Conversation`) | A unique pair of accounts, stored in sorted account-ID order. |
| `messages` (`Message`) | Message content, sender, conversation, and creation time. |
| `notifications` (`Notification`) | Notification type, text, read status, and recipient account. |

The account, profile, session, friendship, and content models define the foreign keys and delete behavior. OAuth account and API key tables mentioned in older schema notes are not represented by current SQLModel classes.

## Code map

```text
src/ft_transcendence/
  main.py                 FastAPI app and router registration
  config/config.py        Environment-backed application settings
  database/               Engine, sessions, table creation, role bootstrap
  dependencies.py         Database, authentication, and permission dependencies
  models/                  SQLModel tables and request/response schemas
  routers/                 HTTP endpoints, grouped by feature
  utils/security.py        Password hashing and session authentication
```

For the current friendship work, start with `routers/friendships.py`, `models/friendship.py`, and the cursor helpers in `routers/accounts.py`. `get_current_account` and `get_db` are the common authentication and database dependencies.

## Run locally

Requirements: Python 3.14 (see `.python-version`), [`uv`](https://docs.astral.sh/uv/), Docker, and Docker Compose.

1. Check the database settings in `.env.example`. Docker Compose and the current Pydantic settings configuration both read this file. It contains development defaults; use local-only credentials when needed and do not commit real secrets.
2. Start PostgreSQL:

   ```sh
   docker compose up -d database
   ```

3. Install the project dependencies:

   ```sh
   uv sync
   ```

4. Start the API:

   ```sh
   uv run fastapi dev src/ft_transcendence/main.py
   ```

The application lifespan creates tables from the SQLModel metadata and bootstraps authorization roles and permissions. The development API documentation is available at `/docs` while the server is running.

Stop the local database with `docker compose down`.

## Database notes

The current application schema is defined by the SQLModel classes in `src/ft_transcendence/models/`; startup calls `SQLModel.metadata.create_all`. `db.sql` is an older schema draft: it uses different table names, ID types, and columns from the models. Do not use it as the schema for this application without first reconciling it with the models.

Two configuration details are useful when changing local database settings:

- `Settings.model_config` currently reads `.env.example` directly, even though the Makefile also copies it to `.env`.
- `database/database.py` builds the connection URL without passing the configured `DB_PORT`; the current defaults assume PostgreSQL is on port `5432`.

If setup needs a non-default port or a normal untracked `.env`, adjust those settings/connection code as part of the setup work.

## Suggested next steps for a contributor

1. Finish the friendship request lifecycle: sent-request listing, accept with requester/addressee ownership checks, and delete behavior for pending and accepted records.
2. Add authentication and ownership checks consistently to friendship handlers, including the placeholder handlers as they are implemented.
3. Implement the profile handlers or agree which other contributor owns them; they are registered but currently return no data.
4. Keep unfinished content routers disabled until their handlers are implemented, then register and verify them in `main.py`.
5. Reconcile `db.sql` and the database configuration with the SQLModel schema and the desired local environment workflow.
