*This project has been created as part of the 42 curriculum by aakherra, houardi, mnasih, anlibrin, ahoummad.*

# Echos (`ft_transcendence`)

## Description

**Echos** is a full-stack social networking web application built as part of the 42 Common Core `ft_transcendence` project. It enables users to connect with friends, publish posts and nested comments with image attachments, discover trending discussions, exchange real-time direct messages, track live friend presence and notifications, and manage communities (**Secret Societies**) through a documented, key-authenticated Public API.

### Key Features

- **User Accounts & Authentication**: Registration, Argon2-hashed passwords, `HttpOnly`/`Secure`/`SameSite=Lax` session cookies, multi-session viewing and revocation, email/password updates, and account deletion.
- **Profiles & Avatars**: Customizable display names, bios, avatar upload/replacement (server-validated & stripped of metadata), and profile search.
- **Posts, Nested Comments, Likes & Bookmarks**: Unified post/comment tree with unlimited reply nesting, image attachments (`PNG`, `JPEG`, `WEBP`, `GIF`), likes, bookmarks, and cursor-based pagination.
- **Feeds & Search**: Friends feed (`GET /feed/friends`), 48-hour engagement-weighted Trending feed (`GET /feed/trending`), and case-insensitive post & profile search.
- **Friends & Real-Time Presence**: Send, accept, decline, cancel, filter, and sort friend requests; view real-time online/offline friend status over Server-Sent Events (SSE).
- **Direct Messaging & Live Sync**: 1-to-1 conversations with cursor-paginated message history, message deletion, unread chat counts, live SSE delivery (`new_message`, `message_deleted`), and automatic query sync across devices.
- **Complete Creation / Update / Deletion Notifications**: Persistent notifications and live SSE `data_changed` refresh events covering account, session, API key, profile/avatar, post, comment, like, bookmark, friendship, message, and society creations, updates, and deletions.
- **Secret Societies & Public API (`/api/v1`)**: Role-based communities (`owner`, `moderator`, `member`, public/private visibility) accessible via named, SHA-256-hashed `X-API-Key` tokens, rate-limited with SlowAPI and documented via isolated Swagger UI (`/api/v1/docs`) and ReDoc (`/api/v1/redoc`).
- **Role-Based Access Control (RBAC)**: Database-bootstrapped `USER` and `ADMIN` roles with granular permissions enforced on routes.
- **Internationalization & RTL**: Full UI localization in **English (`en`)**, **French (`fr`)**, and **Arabic (`ar`)** with automatic RTL layout mirroring.
- **Accessible Legal Pages**: Dedicated **Privacy Policy** (`/privacy`) and **Terms of Service** (`/terms`) pages linked from authentication and error views.

---

## Instructions

### Prerequisites

- **Containerized deployment (recommended)**:
  - [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/)
  - `make` (optional convenience wrapper)
- **Local development (optional)**:
  - Python `3.14` and [`uv`](https://docs.astral.sh/uv/)
  - Node.js `24+` and `npm`

### Environment Configuration

1. Clone the repository and enter the project root:

   ```sh
   git clone <repository-url>
   cd ft_transcendence
   ```

2. Create the root `.env` file from `.env.example` and configure your credentials:

   ```sh
   cp .env.example .env
   ```

   Variables in `.env.example`:

   | Variable | Description | Default / Example |
   |---|---|---|
   | `DB_DRIVERNAME` | SQLAlchemy database driver | `postgresql+psycopg` |
   | `DB_NAME` | PostgreSQL database name | `ft_transcendence` |
   | `DB_USER` | PostgreSQL user | `postgres` |
   | `DB_PASSWORD` | PostgreSQL password | `change_me` |
   | `DB_PORT` | PostgreSQL port | `5432` |
   | `DB_HOST` | Database host (`localhost` for host dev; overridden to `database` in Compose) | `localhost` |
   | `HTTPS_PORT` | Host port mapped to Caddy HTTPS (`443`) | `8443` |

### Running with Docker Compose (Single Command)

Start the entire stack (PostgreSQL 16, FastAPI backend, background `upload-worker`, and Caddy HTTPS reverse proxy):

```sh
make build
# or: docker compose up -d --build
```

Once healthy:
- **Web App (HTTPS)**: `https://localhost:8443` (Caddy serves a local self-signed certificate via `tls internal`)
- **Public API Docs**: `https://localhost:8443/api/v1/docs` and `https://localhost:8443/api/v1/redoc`
- **Backend API Docs** (proxied under `/api`): `https://localhost:8443/api/docs`

Optional sample data & useful commands:

```sh
make status    # Check running containers
make logs      # Follow container logs
make down      # Stop containers
make fclean    # Stop containers and remove volumes
```

### Running Locally (Development)

1. Ensure PostgreSQL is running (and Compose stack is stopped if running):

   ```sh
   make down
   docker compose up -d database
   ```

2. Run the backend (from the repo root, or see [backend/README.md](backend/README.md)):

   ```sh
   cp backend/.env.example backend/.env
   make dev
   ```

3. Run the frontend dev server (in another terminal):

   ```sh
   cd frontend
   npm install
   npm run dev
   ```

4. Run backend checks and tests:

   ```sh
   make check-fastapi
   make test
   ```

---

## Team Information

| 42 Login | Assigned Roles | Responsibilities |
|---|---|---|
| `ahoummad` | Product Owner (PO), Developer | Defines feature priorities and acceptance criteria. Develops the public API, societies, posts, and ranked feeds. |
| `anlibrin` | Project Manager (PM), Developer | Coordinates tasks, tracks milestones, and follows up on blockers. Develops sessions, permissions, friendships, and direct messaging. |
| `mnasih` | Tech Lead (TL), Developer | Guides technical decisions and frontend–backend integration. Develops accounts, profiles, and background upload cleanup. |
| `aakherra` | Developer | Builds the feed and profile interfaces, implements responsive and right-to-left layouts, and handles cross-browser compatibility. |
| `houardi` | Developer | Implements live event streaming, presence, and notifications. Maintains Docker Compose and the Caddy HTTPS configuration. |

---

## Project Management

- **Task distribution.** We divided work by feature, with frontend and backend responsibilities listed in the team table above. We developed changes on feature branches and reviewed them through GitHub pull requests.
- **Meetings.** We met every week to review progress and coordinate upcoming tasks. During some periods, we met daily.
- **Tools and communication.** We tracked tasks in Trello and used Discord for team discussions and day-to-day coordination.

---

## Technical Stack

### Frontend

- **React 19, TypeScript, React Router 8, and Vite 8** power the single-page app. Shared React components keep post cards consistent across feeds and profiles. React Router handles navigation, TypeScript checks component and API types, and Vite runs the development server and builds the app.
- **TanStack Query** manages paginated feeds and optimistic updates so a like or bookmark appears immediately. Server-sent events (SSE) tell the client when to refresh cached data after changes elsewhere.
- **i18next and Tailwind CSS** support English, French, and Arabic. Tailwind’s logical spacing utilities let the same components follow either left-to-right or right-to-left reading order.
- **React Hook Form and Zod** validate form input before submission. **@hey-api/openapi-ts** generates the TypeScript client from the backend’s OpenAPI schema, and **Axios** reports upload progress.

### Backend

- **Python 3.14, FastAPI, Pydantic, and Uvicorn** serve the API. FastAPI uses Pydantic models for request validation and to generate the OpenAPI contract consumed by the frontend, keeping both sides aligned as endpoints change.
- **SQLModel, SQLAlchemy, and psycopg** connect Python models to PostgreSQL. Shared model definitions describe tables and relationships, while SQLAlchemy supports the joins and recursive queries used by the feed.
- **Pillow** validates and re-encodes uploaded images. **pwdlib** hashes passwords with Argon2, and **SlowAPI** enforces request limits on the public API.

### Database and infrastructure

- **PostgreSQL 16** fits the relationships among accounts, posts, replies, and friendships. Foreign keys preserve those relationships, and unique constraints prevent duplicate likes and bookmarks even when requests arrive together. Recursive queries traverse reply trees for feed ranking, and composite indexes support cursor pagination.
- **Docker Compose** starts the database, API, frontend, and upload worker together. The worker shares the backend’s upload volume so it can clean up files outside the request cycle.
- **Caddy 2** serves the frontend over HTTPS and proxies API traffic under the same origin, giving the browser one address for both.

---

## Database Schema

The diagrams show primary and foreign keys from the [backend models](backend/src/ft_transcendence/app/features). Each relationship is labeled with the foreign key on the referencing table.

### Accounts and access

```mermaid
erDiagram
    accounts {
        int id PK
        int role_id FK
    }
    profiles {
        int account_id PK, FK
    }
    sessions {
        int id PK
        int account_id FK
    }
    api_keys {
        int id PK
        int account_id FK
    }
    role {
        int id PK
    }
    permission {
        int id PK
    }
    role_permission {
        int role_id PK, FK
        int permission_id PK, FK
    }
    role |o..o{ accounts : role_id
    accounts ||--o| profiles : account_id
    accounts ||..o{ sessions : account_id
    accounts ||..o{ api_keys : account_id
    role ||--o{ role_permission : role_id
    permission ||--o{ role_permission : permission_id
```

### Posts, societies and uploads

```mermaid
erDiagram
    posts {
        int id PK
        int account_id FK
        int society_id FK
        int parent_id FK
    }
    societies {
        int id PK
        int owner_id FK
    }
    society_members {
        int id PK
        int society_id FK
        int account_id FK
    }
    post_likes {
        int id PK
        int post_id FK
        int account_id FK
    }
    bookmarks {
        int id PK
        int post_id FK
        int account_id FK
    }
    uploaded_files {
        int id PK
        int profile_id FK, UK
        int post_id FK, UK
    }
    accounts ||..o{ posts : account_id
    societies |o..o{ posts : society_id
    posts |o..o{ posts : parent_id
    accounts ||..o{ societies : owner_id
    societies ||..o{ society_members : society_id
    accounts ||..o{ society_members : account_id
    posts ||..o{ post_likes : post_id
    accounts ||..o{ post_likes : account_id
    posts ||..o{ bookmarks : post_id
    accounts ||..o{ bookmarks : account_id
    profiles |o..o| uploaded_files : profile_id
    posts |o..o| uploaded_files : post_id
```

### Friendships, chat and notifications

```mermaid
erDiagram
    friendships {
        int id PK
        int requester_id FK
        int addressee_id FK
    }
    conversations {
        int id PK
        int user1_id FK
        int user2_id FK
    }
    messages {
        int id PK
        int conversation_id FK
        int sender_id FK
    }
    notifications {
        int id PK
        int user_id FK
        int actor_id FK
        int target_id FK
        int conversation_id FK
    }
    accounts ||..o{ friendships : requester_id
    accounts ||..o{ friendships : addressee_id
    accounts ||..o{ conversations : user1_id
    accounts ||..o{ conversations : user2_id
    conversations ||..o{ messages : conversation_id
    accounts ||..o{ messages : sender_id
    accounts ||..o{ notifications : user_id
    accounts |o..o{ notifications : actor_id
    posts |o..o{ notifications : target_id
    conversations |o..o{ notifications : conversation_id
```

An uploaded file can belong to one profile or one post, or stay unattached. A database check constraint enforces this rule.

### Tables & Key Fields

| Table | Key Fields & Types | Purpose & Relationships |
|---|---|---|
| `accounts` | `id` (PK, int), `email` (varchar 255, unique), `password_hash` (varchar 1255), `role_id` (FK -> `role.id`, nullable), `created_at` (timestamp) | Core user credentials and role link. |
| `profiles` | `account_id` (PK/FK -> `accounts.id` CASCADE), `display_name` (varchar 50), `bio` (varchar 150, nullable) | Public user profile info. |
| `sessions` | `id` (PK), `account_id` (FK -> `accounts.id` CASCADE), `token_hash` (varchar 128, unique), `ip_address` (varchar 45), `user_agent` (varchar 512), `created_at`, `expires_at` (timestamptz) | Hashed cookie-backed user sessions. |
| `role`, `permission`, `role_permission` | `id`, `name` (unique); join table (`role_id`, `permission_id` composite PK) | RBAC roles (`ADMIN`, `USER`) and granular permissions. |
| `posts` | `id` (PK), `account_id` (FK -> `accounts.id` CASCADE), `society_id` (FK -> `societies.id` CASCADE, nullable), `parent_id` (FK -> `posts.id` CASCADE, nullable), `content` (text, nullable), `created_at` (timestamptz) | Unified table for top-level posts, society posts, comments, and nested replies. |
| `post_likes` | `id` (PK), `post_id` (FK -> `posts.id` CASCADE), `account_id` (FK -> `accounts.id` CASCADE), `created_at` (timestamptz) | Unique (`post_id`, `account_id`) post/comment likes. |
| `bookmarks` | `id` (PK), `post_id` (FK -> `posts.id` CASCADE), `account_id` (FK -> `accounts.id` CASCADE), `created_at` (timestamptz) | Unique (`post_id`, `account_id`) saved posts/comments. |
| `friendships` | `id` (PK), `requester_id` (FK), `addressee_id` (FK), `status` (enum: `pending`, `accepted`), `created_at` | Enforces `requester_id != addressee_id` and unique unordered pair index (`least`/`greatest`). |
| `conversations` | `id` (PK), `user1_id` (FK), `user2_id` (FK), `creation_date`, `updated_at` | Enforces `user1_id < user2_id` and unique pair. |
| `messages` | `id` (PK), `conversation_id` (FK -> `conversations.id` CASCADE), `sender_id` (FK -> `accounts.id` CASCADE), `content` (text), `created_at` | Direct messages inside conversations. |
| `notifications` | `id` (PK), `user_id` (FK), `actor_id` (FK, nullable), `target_id` (FK -> `posts.id`, nullable), `conversation_id` (FK -> `conversations.id`, nullable), `type` (varchar 50), `title` (varchar 255), `message` (text), `is_read` (bool), `creation_date` | Notifications for creation, update, and deletion actions across chat, social interactions, account/security, and societies. |
| `societies` | `id` (PK), `name` (varchar 80, unique), `description` (text, nullable), `is_public` (bool), `owner_id` (FK -> `accounts.id` CASCADE), `created_at`, `updated_at` (timestamptz) | Communities / Secret Societies. |
| `society_members` | `id` (PK), `society_id` (FK), `account_id` (FK), `role` (`owner`, `moderator`, `member`), `joined_at` (timestamptz) | Unique (`society_id`, `account_id`) membership & role. |
| `api_keys` | `id` (PK), `name` (varchar 50), `key_hash` (varchar 64, unique), `account_id` (FK), `created_at` | Unique (`account_id`, `name`) API keys (max 10 per account). |
| `uploaded_files` | `id` (PK), `path` (str, unique), `deleted` (bool), `profile_id` (FK, unique, SET NULL), `post_id` (FK, unique, SET NULL), `created_at` | Tracks avatars and post/comment attachments for access control & cleanup. |

---

## Features List

| Feature | Contributor(s) | Description |
|---|---|---|
| **Accounts & Auth Sessions** | Mohamed Nasih, Anas Librini | Signup, Argon2 password hashing, login/logout with secure `HttpOnly` cookies, active session list & revocation, email/password updates, password-confirmed account deletion. |
| **RBAC Permissions (Backend)** | Anas Librini, Achraf Hoummada | Backend `ADMIN` and `USER` roles with seeded permissions checked via FastAPI dependencies (`require_permission`) and admin/owner deletion guards. |
| **Profiles & Avatars** | Mohamed Nasih, Aymane Akherraz, Anas Librini | Profile viewing with friendship & stats counters, bio/display-name editing, Pillow-sanitized PNG avatar uploads, profile search. |
| **Unified Posts, Comments & Replies** | Achraf Hoummada, Aymane Akherraz, Mohamed Nasih | Self-referential `posts` table supporting top-level posts, nested comments/replies, and image attachments with access-controlled streaming. |
| **Likes, Bookmarks & Feeds** | Achraf Hoummada, Aymane Akherraz, Mohamed Nasih | Optimistic like/bookmark toggles, Friends feed, and 48-hour engagement-ranked Trending feed using recursive CTE reply counts. |
| **Friends System** | Anas Librini, Aymane Akherraz | Friend requests (send, accept, decline, cancel, remove), row-locked mutations, searchable & sortable request/friend lists. |
| **Direct Messaging** | Anas Librini, Aymane Akherraz | 1-to-1 DM conversations auto-created on first message, newest-first cursor-paginated chat history, message deletion, unread counts, and live cross-device sync. |
| **Real-Time Presence, C/U/D Notifications & SSE** | Hicham Ouardi, Mohamed Nasih | `EventHub` + `/events` SSE stream pushing friend online/offline status, persistent notifications across all creation/update/deletion actions, and `data_changed` live cache refreshes. |
| **Secret Societies & Public API** | Achraf Hoummada | `/api/v1/*` endpoints authenticated via `X-API-Key`, rate-limited, documented with dedicated Swagger UI/ReDoc, and supporting public/private societies. |
| **Background Upload Cleanup** | Mohamed Nasih | `upload-worker` service polling every 60s to remove deleted/orphaned upload files from disk. |
| **i18n (EN/FR/AR) & RTL Support** | Mohamed Nasih, Aymane Akherraz | Full translation namespaces for English, French, and Arabic with mirrored RTL layouts. |
| **Cross-Browser Compatibility** | Aymane Akherraz | Tested and styled with standard web APIs (`EventSource`, Popover API, Tailwind CSS logical properties) for Google Chrome, Mozilla Firefox, Microsoft Edge, and Apple Safari. |
| **HTTPS Deployment** | Hicham Ouardi | Docker Compose orchestration with Caddy reverse proxy serving the frontend and backend over HTTPS. |

---

## Modules

| Category | Module | Type | Points | Implementation & Justification | Contributor(s) |
|---|---|---|---|---|---|
| **Web** | Use a framework for both frontend and backend | Major | 2 | **React 19 + React Router 8** (frontend) and **FastAPI** (backend). | All team members |
| **Web** | Real-time features (WebSockets or similar) | Major | 2 | **Server-Sent Events (SSE)** via `EventHub` and `/events` streaming live friend presence, notifications, friendship changes, and new message events with `Last-Event-ID` replay. | Hicham Ouardi, Mohamed Nasih |
| **Web** | Allow users to interact with other users | Major | 2 | Full **direct chat** (`/messages`, `/conversations`), **profile system** (`/accounts/{id}/profiles`), and **friends system** (`/friendships`). | Anas Librini, Aymane Akherraz |
| **Web** | Public API with secured API key, rate limiting, docs, 5+ endpoints | Major | 2 | `/api/v1/*` secured by SHA-256 hashed `X-API-Key` tokens, `SlowAPI` (`60/min`), dedicated `/api/v1/docs` & `/api/v1/redoc`, and 19 endpoints across `GET`, `POST`, `PUT`, `DELETE`. | Achraf Hoummada |
| **Web** | Use an ORM for the database | Minor | 1 | **SQLModel / SQLAlchemy** ORM models, relationships, and parameterized queries across all features. | All backend contributors |
| **Web** | Complete notification system for all creation, update, and deletion actions | Minor | 1 | Persistent notifications (`notify`) and live SSE events (`notification` + `data_changed`) covering C/U/D operations across accounts, sessions, API keys, profiles, posts, comments, likes, bookmarks, friendships, messages, and societies. | Hicham Ouardi, Mohamed Nasih |
| **Web** | File upload and management system | Minor | 1 | Avatar and post/comment image uploads (`PNG`, `JPEG`, `WEBP`, `GIF`) with client + server validation, Pillow sanitization, upload progress bars, previews, auth/access-controlled streaming, deletion, and `upload-worker` cleanup. | Mohamed Nasih, Aymane Akherraz, Achraf Hoummada |
| **A11y & i18n** | Support for multiple languages (3+ languages) | Minor | 1 | **English (`en`)**, **French (`fr`)**, and **Arabic (`ar`)** via `i18next` with `LanguageSelect` switcher. | Mohamed Nasih, Aymane Akherraz |
| **A11y & i18n** | Right-to-left (RTL) language support | Minor | 1 | Arabic (`ar`) dynamically sets `dir="rtl"` and mirrors layouts using Tailwind logical CSS properties. | Aymane Akherraz, Mohamed Nasih |
| **A11y & i18n** | Support for additional browsers | Minor | 1 | Compatible across **Google Chrome**, **Mozilla Firefox**, **Microsoft Edge**, and **Apple Safari** using standard ES2022, `EventSource`, Popover API, and Tailwind CSS v4 layouts with documented browser limitations below. | Aymane Akherraz |
| **User Management** | Standard user management and authentication | Major | 2 | Signup, login, session cookies, profile editing, avatar upload with default fallback, friend connections, online status, and profile pages. | Mohamed Nasih, Anas Librini, Aymane Akherraz |
| **Modules of choice** | Custom Module: Unified Post, Discussion & Ranked Feed System | Major | 2 | Unified self-referential `posts` tree (posts, comments, unlimited nested replies), concurrency-safe likes & bookmarks with optimistic UI sync, Friends feed (`/feed/friends`), and 48-hour recursive-CTE Trending ranking (`/feed/trending`) with ranked keyset cursors (see justification below). | Achraf Hoummada, Aymane Akherraz |
| **Modules of choice** | Custom Module: Multi-Session Management & Remote Revocation | Minor | 1 | Tracks per-device SHA-256 hashed sessions with IP & parsed browser/OS metadata (`bowser`), highlights the active session, supports remote revocation (`DELETE /sessions/{id}`), and closes revoked SSE streams on heartbeat checks (see justification below). | Anas Librini |

**Total Claimed Points:** **19 points** (6 Major = 12 pts + 7 Minor = 7 pts; exceeds the 14-point minimum).

> *Note: Backend RBAC (`ADMIN`/`USER`) and API-only Secret Societies (`/api/v1/societies`) are implemented on the server, so `Advanced permissions system` and `An organization system` are intentionally not claimed as user-facing modules.*

### Browser Support & Known Limitations

- **Supported Browsers:** **Google Chrome** (latest stable), **Mozilla Firefox** (128+), **Microsoft Edge** (128+), and **Apple Safari** (17.4+) for full Tailwind CSS v4 (`@layer`, CSS nesting/logical properties) and native HTML `popover="auto"` support.
- **Self-Signed Local TLS:** Caddy uses `tls internal` for local HTTPS (`https://localhost:8443`). On Firefox, Safari, and Edge, the local self-signed certificate warning must be accepted once per browser so `fetch` and `EventSource` (`/api/events`) requests succeed.
- **Safari Cookie & Hostname Strictness:** Session cookies use `Secure` + `SameSite=Lax`; in Safari, testing over plain HTTP on non-`localhost` LAN IPs is blocked by browser `Secure` cookie rules (use HTTPS with `SITE_ADDRESS` matching the hostname).

### Custom Module Justifications

#### Unified Post, Discussion & Ranked Feed System (Major, 2 points)

- **Why did we choose it?** Discussion is central to Echos. A reply several levels deep can revive an older post. We wanted readers to find that conversation from Home and open the thread with its context intact.
- **What technical challenges does it address?** Posts and replies share a table linked by `parent_id`. A recursive SQL query traces recent replies back to the original post and counts each commenter once per discussion. Trending scores each public thread as `likes + bookmarks + 2 × distinct commenters`. Pagination starts with a 48-hour lookback and carries its start time, the last score, the post timestamp, and the ID into the next request. The timestamp and ID break ties. New activity can still change a thread’s score between requests. [Ranking query](backend/src/ft_transcendence/app/features/feed/repository.py) · [Feed pagination](backend/src/ft_transcendence/app/features/feed/service.py)
- **How does it add value?** Following lets readers catch up with friends. Trending helps them discover active public discussions, including older threads with recent replies. Ten replies from one person contribute the same commenter weight as one reply, so participation from several people carries more weight.
- **Why does it merit Major status (2 points)?** The module connects three substantial pieces of work. The database represents nested conversations and enforces one like and one bookmark per account per post. The API ranks and paginates entire discussions using activity across several tables. The frontend updates reactions immediately and reconciles them across views, so a reader can interact with the same post from a feed or its detail page. [Like updates](frontend/src/hooks/likes.ts) · [Bookmark updates](frontend/src/hooks/bookmarks.ts)

#### Multi-Session Management & Remote Revocation (Minor, 1 point)

- **Why did we choose it?** Members may use Echos on a campus computer and a personal phone. Someone who leaves the campus computer signed in needs a way to end that session from the phone.
- **What technical challenges does it address?** The settings page identifies the current session and uses each session’s user-agent string to display browser and device information. The API checks that the session belongs to the requesting account before deleting it. An already-open event stream periodically rechecks its own session and closes when it detects revocation. [Session settings](frontend/src/features/settings/components/ActiveSessions.tsx) · [Revocation endpoint](backend/src/ft_transcendence/app/features/auth/router.py) · [Event stream check](backend/src/ft_transcendence/app/features/events/router.py)
- **How does it add value?** A member can review signed-in browsers, identify the session left on a shared computer, and sign it out while continuing to use their phone.
- **Why does it merit Minor status (1 point)?** It extends the existing login system with one focused capability. Selective sign-out requires the settings UI, account-scoped database operation, and live connection checks to agree on which session to end.

---

## Individual Contributions

- **Aymane Akherraz (`aakherra`)**: Built core React UI pages and components (home feed, post cards, comment threads, post/comment creation with media preview, likes/bookmarks UI, profile/settings forms, mobile drawer/bottom nav, and RTL/accessibility polish). Challenge: keeping optimistic UI state in sync across nested comments and feeds, solved with targeted TanStack Query cache updaters (`postHelpers.ts`, `likes.ts`, `bookmarks.ts`).
- **Hicham Ouardi (`houardi`)**: Implemented the SSE `EventHub` and `/events` endpoint for live friend presence (`onlineById`), real-time notifications/chat events, notification management endpoints, and the Caddy + Docker Compose HTTPS setup. Challenge: preventing stale online status across multiple open tabs, solved by tracking per-user subscription sets and verifying session validity on heartbeats.
- **Mohamed Nasih (`mnasih`)**: Built accounts, profiles, i18n translations (AR/EN/FR) & legal pages, frontend API hooks/OpenAPI TypeScript client generation, and backend test fixtures. Challenge: coordinating OpenAPI schema changes cleanly with the frontend, solved by generating typed clients via `@hey-api/openapi-ts` and sharing upload validation rules.
- **Anas Librini (`anlibrin`)**: Implemented auth sessions & multi-device remote session revocation, direct messaging & conversations, the friendships system (including searchable/sortable request listings and row-level locking on mutations), RBAC permissions, FastAPI lifespan startup, and security fixes (wildcard escaping, password-confirmed deletion). Challenge: preventing duplicate friendships/conversations under concurrent requests, solved with DB constraints (`least`/`greatest` unique index, `user1_id < user2_id`) and `with_for_update()`.
- **Achraf Hoummada (`ahoummad`)**: Designed the unified self-referential `posts` table (posts, comments, nested replies), Secret Societies system, `/api/v1` Public API with named SHA-256 API keys and isolated docs, 48-hour trending feed scoring with recursive CTEs, composite cursor-pagination indexes, and integration test coverage. Challenge: paginating posts and ranked feeds deterministically with identical timestamps, solved with keyset tuple cursors (`(created_at, id)` and `(score, created_at, id)`).

---

## Resources

### Documentation & References
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLModel Documentation](https://sqlmodel.tiangolo.com/) & [SQLAlchemy 2.0 Docs](https://docs.sqlalchemy.org/)
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/)
- [React Documentation](https://react.dev/) & [React Router Documentation](https://reactrouter.com/)
- [TanStack Query Documentation](https://tanstack.com/query/latest)
- [Tailwind CSS v4 Documentation](https://tailwindcss.com/docs)
- [i18next Documentation](https://www.i18next.com/)
- [Caddy Server Documentation](https://caddyserver.com/docs/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)

### Use of AI
AI coding assistants were used during development to assist with:
- Drafting boilerplate schemas, i18n translation keys (AR/EN/FR), and documentation (`backend/README.md`, `README.md`).
