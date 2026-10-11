# Database Schema

This database supports user management, authentication, social interactions, private messaging, notifications, and API access.

## Tables

| Table | Description |
|---|---|
| `role` | Stores available user roles, such as `USER` and `ADMIN`. |
| `permission` | Stores individual permissions that can be assigned to roles. |
| `role_permission` | Links roles to their assigned permissions. |
| `account` | Stores user accounts, credentials, and assigned roles. |
| `profile` | Stores additional personal information for each account. |
| `oauth_account` | Links accounts to external OAuth providers. |
| `post` | Stores posts created by users. |
| `comment` | Stores comments on posts and their authors. |
| `post_like` | Records which users like which posts and prevents duplicate likes. |
| `friendship` | Manages relationships and requests between users, including their status. |
| `conversation` | Represents a private conversation between exactly two users. |
| `message` | Stores messages sent within conversations. |
| `notification` | Stores notifications received by users and tracks whether they have been read. |
| `api_key` | Stores hashed API keys associated with accounts for API authentication. |

## Relationships Overview

- **Accounts and Roles:** Each account has one role; roles can have multiple permissions.
- **Authentication:** Accounts support password-based authentication and external OAuth providers.
- **Social Interactions:** Users can create posts, comment, like posts, and manage friendships.
- **Private Messaging:** Each conversation has exactly two distinct participants and can contain multiple messages.
- **Notifications:** Users can receive and manage their notifications.
- **API Access:** Accounts can have multiple API keys.

## Notes

- Primary keys uniquely identify records.
- Foreign keys maintain relationships between tables.
- `role_permission` represents a many-to-many relationship between roles and permissions.
- Conversation constraints prevent self-conversations and duplicate conversations between the same two users.
- API keys are stored as hashes rather than raw secrets.
