from typing import Annotated

from fastapi import APIRouter, Depends, Form, Query

from ft_transcendence.app.common.types import TrimmedStr
from ft_transcendence.app.core.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.app.features.posts.schema import (
    PaginatedPosts,
    PostCreate,
    PostRead,
)
from ft_transcendence.app.features.societies import members, messages, posts, service
from ft_transcendence.app.features.societies.schema import (
    PaginatedSocieties,
    PaginatedSocietyMembers,
    PaginatedSocietyMessages,
    SocietyCreate,
    SocietyMemberAdd,
    SocietyMemberRead,
    SocietyMemberRoleUpdate,
    SocietyMessageCreate,
    SocietyMessageRead,
    SocietyPostUpdate,
    SocietyRead,
    SocietyUpdate,
)

society_router = APIRouter(prefix="/societies", tags=["societies"])


@society_router.post("", response_model=SocietyRead, status_code=201)
def create_society(
    payload: SocietyCreate,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("societies.create"))],
) -> SocietyRead:
    """Create a new society; the creator becomes the owner."""
    return service.create_society(db, current_account, payload)


@society_router.get("", response_model=PaginatedSocieties)
def list_societies(
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("societies.read"))],
    q: TrimmedStr | None = None,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedSocieties:
    """List or search societies."""
    return service.list_societies(db, current_account.id, q, cursor, limit)


@society_router.get("/me", response_model=PaginatedSocieties)
def list_my_societies(
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("societies.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedSocieties:
    """List societies the authenticated account is a member of."""
    return service.list_my_societies(db, current_account.id, cursor, limit)


@society_router.get("/{society_id}", response_model=SocietyRead)
def get_society(
    society_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("societies.read"))],
) -> SocietyRead:
    """View details for a single society."""
    return service.get_society(db, society_id, current_account.id)


@society_router.patch("/{society_id}", response_model=SocietyRead)
def update_society(
    society_id: int,
    payload: SocietyUpdate,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("societies.update"))],
) -> SocietyRead:
    """Edit a society (owner/moderator; only owner can change visibility)."""
    return service.update_society(db, society_id, current_account, payload)


@society_router.delete("/{society_id}", status_code=204)
def delete_society(
    society_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("societies.delete"))],
) -> None:
    """Delete a society (owner or site admin)."""
    service.delete_society(db, society_id, current_account)


@society_router.post("/{society_id}/join", response_model=SocietyMemberRead, status_code=201)
def join_society(
    society_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("societies.read"))],
) -> SocietyMemberRead:
    """Join a public society as a regular member."""
    return members.join_society(db, society_id, current_account.id)


@society_router.delete("/{society_id}/leave", status_code=204)
def leave_society(
    society_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("societies.read"))],
) -> None:
    """Leave a society."""
    members.leave_society(db, society_id, current_account.id)


@society_router.get("/{society_id}/members", response_model=PaginatedSocietyMembers)
def list_society_members(
    society_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("societies.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedSocietyMembers:
    """List members and their society roles."""
    return members.list_members(db, society_id, current_account.id, cursor, limit)


@society_router.post("/{society_id}/members", response_model=SocietyMemberRead, status_code=201)
def add_society_member(
    society_id: int,
    payload: SocietyMemberAdd,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("societies.update"))],
) -> SocietyMemberRead:
    """Add a user to a society (owner or moderator)."""
    return members.add_member(db, society_id, current_account.id, payload)


@society_router.patch("/{society_id}/members/{account_id}", response_model=SocietyMemberRead)
def update_society_member_role(
    society_id: int,
    account_id: int,
    payload: SocietyMemberRoleUpdate,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("societies.update"))],
) -> SocietyMemberRead:
    """Promote, demote, or transfer ownership to a society member (owner only)."""
    return members.update_member_role(
        db,
        society_id,
        account_id,
        current_account.id,
        payload,
    )


@society_router.delete("/{society_id}/members/{account_id}", status_code=204)
def remove_society_member(
    society_id: int,
    account_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("societies.update"))],
) -> None:
    """Remove a member from a society (owner or moderator)."""
    members.remove_member(db, society_id, account_id, current_account.id)


@society_router.post("/{society_id}/posts", response_model=PostRead, status_code=201)
def create_society_post(
    society_id: int,
    payload: Annotated[PostCreate, Form(media_type="multipart/form-data")],
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.create"))],
) -> PostRead:
    """Create a post inside a society (members only)."""
    return posts.create_society_post(db, society_id, current_account.id, payload)


@society_router.get("/{society_id}/posts", response_model=PaginatedPosts)
def list_society_posts(
    society_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """List posts inside a society."""
    return posts.list_society_posts(db, society_id, current_account.id, cursor, limit)


@society_router.patch("/{society_id}/posts/{post_id}", response_model=PostRead)
def update_society_post(
    society_id: int,
    post_id: int,
    payload: SocietyPostUpdate,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.create"))],
) -> PostRead:
    """Update a society post's content (author or society owner/moderator)."""
    return posts.update_society_post(
        db,
        society_id,
        post_id,
        current_account.id,
        payload,
    )


@society_router.delete("/{society_id}/posts/{post_id}", status_code=204)
def delete_society_post(
    society_id: int,
    post_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("posts.delete"))],
) -> None:
    """Delete a society post (author, society owner/moderator, or site admin)."""
    posts.delete_society_post(db, society_id, post_id, current_account)


@society_router.post("/{society_id}/chat", response_model=SocietyMessageRead, status_code=201)
def send_society_chat_message(
    society_id: int,
    payload: SocietyMessageCreate,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("societies.read"))],
) -> SocietyMessageRead:
    """Send a message to the society chat (members only)."""
    return messages.send_chat_message(db, society_id, current_account.id, payload)


@society_router.get("/{society_id}/chat", response_model=PaginatedSocietyMessages)
def list_society_chat_messages(
    society_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("societies.read"))],
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> PaginatedSocietyMessages:
    """Retrieve society chat messages newest first (members only)."""
    return messages.list_chat_messages(db, society_id, current_account.id, cursor, limit)


@society_router.delete("/{society_id}/chat/{message_id}", status_code=204)
def delete_society_chat_message(
    society_id: int,
    message_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("societies.read"))],
) -> None:
    """Delete a society chat message (sender or society owner/moderator)."""
    messages.delete_chat_message(db, society_id, message_id, current_account.id)
