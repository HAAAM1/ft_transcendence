from sqlalchemy import func
from sqlmodel import Session, select

from ft_transcendence.app.features.authorization.model import Permission
from ft_transcendence.app.features.authorization.model import Role
from ft_transcendence.app.features.authorization.model import RolePermission


ADMIN_ROLE_NAME = "ADMIN"
USER_ROLE_NAME = "USER"

ACCOUNT_PERMISSIONS = frozenset({
    "accounts.create",
    "accounts.read",
    "accounts.update",
    "accounts.delete",
})
PROFILE_PERMISSIONS = frozenset({
    "profiles.create",
    "profiles.read",
    "profiles.update",
})
POST_PERMISSIONS = frozenset({
    "posts.create",
    "posts.read",
    "posts.delete",
})
COMMENT_PERMISSIONS = frozenset({
    "comments.create",
    "comments.read",
    "comments.delete",
})
REPLY_PERMISSIONS = frozenset({
    "replies.create",
    "replies.read",
    "replies.delete",
})
POST_LIKE_PERMISSIONS = frozenset({
    "post_likes.create",
    "post_likes.delete",
})
BOOKMARK_PERMISSIONS = frozenset({
    "bookmarks.create",
    "bookmarks.read",
    "bookmarks.delete",
})
SOCIETY_PERMISSIONS = frozenset({
    "societies.create",
    "societies.read",
    "societies.update",
    "societies.delete",
})
FRIENDSHIP_PERMISSIONS = frozenset({
    "friendships.create",
    "friendships.read",
    "friendships.update",
    "friendships.delete",
})
CONVERSATION_PERMISSIONS = frozenset({
    "conversations.read",
    "conversations.delete",
})
MESSAGE_PERMISSIONS = frozenset({
    "messages.create",
    "messages.read",
    "messages.delete",
})
SESSION_PERMISSIONS = frozenset({
    "sessions.create",
    "sessions.read",
    "sessions.delete",
})

# Permissions required by the API resources currently exposed by the routers.
REQUIRED_PERMISSIONS = (
    ACCOUNT_PERMISSIONS
    | PROFILE_PERMISSIONS
    | POST_PERMISSIONS
    | COMMENT_PERMISSIONS
    | REPLY_PERMISSIONS
    | POST_LIKE_PERMISSIONS
    | BOOKMARK_PERMISSIONS
    | SOCIETY_PERMISSIONS
    | FRIENDSHIP_PERMISSIONS
    | CONVERSATION_PERMISSIONS
    | MESSAGE_PERMISSIONS
    | SESSION_PERMISSIONS
)

# Admins can moderate public content and accounts and manage their own sessions,
# but cannot impersonate users or access other users' private data.
ADMIN_PERMISSIONS = frozenset({
    "accounts.read",
    "accounts.delete",
    "profiles.read",
    "posts.read",
    "posts.delete",
    "comments.read",
    "comments.delete",
    "replies.read",
    "replies.delete",
    "societies.read",
    "societies.delete",
}) | SESSION_PERMISSIONS

# Normal website users can manage their own account and private resources and
# participate in the site's social features. Ownership checks remain the
# responsibility of each router implementation.
USER_PERMISSIONS = REQUIRED_PERMISSIONS - {"accounts.create"}


def _get_or_create_role(session: Session, name: str) -> Role:
    role = session.exec(
        select(Role).where(func.lower(Role.name) == name.lower())
    ).first()
    if role is None:
        role = Role(name=name)
        session.add(role)
    return role


def _synchronize_role_permissions(
    session: Session,
    role: Role,
    permissions: dict[str, Permission],
    desired_names: frozenset[str],
) -> None:
    grants = session.exec(
        select(RolePermission).where(RolePermission.role_id == role.id)
    ).all()
    grants_by_permission_id = {
        grant.permission_id: grant
        for grant in grants
    }
    desired_permission_ids = {
        permissions[name].id
        for name in desired_names
    }
    managed_permission_ids = {
        permissions[name].id
        for name in REQUIRED_PERMISSIONS
    }

    granted_permission_ids = grants_by_permission_id.keys()
    permission_ids_to_add = desired_permission_ids - granted_permission_ids
    permission_ids_to_remove = (
        granted_permission_ids & managed_permission_ids
    ) - desired_permission_ids

    for permission_id in permission_ids_to_add:
        session.add(
            RolePermission(
                role_id=role.id,
                permission_id=permission_id,
            )
        )

    # Remove only grants managed by this bootstrap. Any custom permission added
    # elsewhere remains untouched.
    for permission_id in permission_ids_to_remove:
        session.delete(grants_by_permission_id[permission_id])


def bootstrap_authorization(session: Session) -> None:
    """Create permissions and synchronize the Admin and website User roles."""
    permissions = {
        permission.name: permission
        for permission in session.exec(select(Permission)).all()
    }
    for name in REQUIRED_PERMISSIONS:
        if name not in permissions:
            permission = Permission(name=name)
            session.add(permission)
            permissions[name] = permission

    admin_role = _get_or_create_role(session, ADMIN_ROLE_NAME)
    user_role = _get_or_create_role(session, USER_ROLE_NAME)

    # Flush server-generated IDs before creating association records.
    session.flush()

    _synchronize_role_permissions(
        session,
        admin_role,
        permissions,
        ADMIN_PERMISSIONS,
    )
    _synchronize_role_permissions(
        session,
        user_role,
        permissions,
        USER_PERMISSIONS,
    )

    session.commit()
