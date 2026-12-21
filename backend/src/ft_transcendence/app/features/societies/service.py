from collections.abc import Sequence

from fastapi import HTTPException, status
from sqlalchemy import and_, or_
from sqlmodel import Session

from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor
from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.core.database import ADMIN_ROLE_NAME
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.posts.model import Post, PostDepth
from ft_transcendence.app.features.posts.schema import (
    PaginatedPosts,
    PostAuthorRead,
    PostCreate,
    PostRead,
)
from ft_transcendence.app.features.posts.service import (
    build_post_reads,
    paginate_posts,
    resolve_parent_post,
)
from ft_transcendence.app.features.societies import repository
from ft_transcendence.app.features.societies.model import (
    Society,
    SocietyMember,
    SocietyMessage,
    SocietyRole,
)
from ft_transcendence.app.features.societies.schema import (
    PaginatedSocieties,
    PaginatedSocietyMembers,
    PaginatedSocietyMessages,
    SocietyCreate,
    SocietyMemberAccountRead,
    SocietyMemberAdd,
    SocietyMemberRead,
    SocietyMemberRoleUpdate,
    SocietyMessageCreate,
    SocietyMessageRead,
    SocietyPostUpdate,
    SocietyRead,
    SocietyUpdate,
)
from ft_transcendence.app.features.uploads.model import UploadedFile
from ft_transcendence.app.features.uploads.service import save_post_image


def _require_society(db: Session, society_id: int) -> Society:
    society = repository.get_society(db, society_id)
    if society is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Society not found",
        )
    return society


def _require_membership(db: Session, society_id: int, account_id: int) -> SocietyMember:
    member = repository.get_member(db, society_id, account_id)
    if member is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must be a member of this society",
        )
    return member


def _require_roles(
    db: Session,
    society_id: int,
    account_id: int,
    allowed_roles: set[SocietyRole],
) -> SocietyMember:
    member = _require_membership(db, society_id, account_id)
    if member.role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient society role",
        )
    return member


def _is_global_admin(db: Session, account: Account) -> bool:
    if account.role_id is None:
        return False
    role = repository.get_role(db, account.role_id)
    return role is not None and role.name == ADMIN_ROLE_NAME


def _build_society_reads(
    db: Session,
    societies: Sequence[Society],
    current_account_id: int,
) -> list[SocietyRead]:
    if not societies:
        return []

    society_ids = [society.id for society in societies]
    member_counts = repository.get_member_counts(db, society_ids)
    post_counts = repository.get_post_counts(db, society_ids)
    my_roles = repository.get_my_roles(db, society_ids, current_account_id)

    return [
        SocietyRead(
            id=society.id,
            name=society.name,
            description=society.description,
            is_public=society.is_public,
            owner_id=society.owner_id,
            member_count=member_counts.get(society.id, 0),
            post_count=post_counts.get(society.id, 0),
            my_role=my_roles.get(society.id),
            created_at=society.created_at,
            updated_at=society.updated_at,
        )
        for society in societies
    ]


def _build_member_reads(
    db: Session,
    members: Sequence[SocietyMember],
) -> list[SocietyMemberRead]:
    if not members:
        return []

    profiles = repository.get_profiles_by_account_id(
        db,
        {member.account_id for member in members},
    )
    results: list[SocietyMemberRead] = []
    for member in members:
        profile = profiles.get(member.account_id)
        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found",
            )
        results.append(
            SocietyMemberRead(
                id=member.id,
                society_id=member.society_id,
                role=member.role,
                joined_at=member.joined_at,
                member=SocietyMemberAccountRead(
                    account_id=profile.account_id,
                    display_name=profile.display_name,
                    avatar_url=profile.avatar_url,
                ),
            )
        )
    return results


def _build_message_reads(
    db: Session,
    messages: Sequence[SocietyMessage],
) -> list[SocietyMessageRead]:
    if not messages:
        return []

    profiles = repository.get_profiles_by_account_id(
        db,
        {message.sender_id for message in messages},
    )
    results: list[SocietyMessageRead] = []
    for message in messages:
        profile = profiles.get(message.sender_id)
        if profile is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found",
            )
        results.append(
            SocietyMessageRead(
                id=message.id,
                society_id=message.society_id,
                content=message.content,
                created_at=message.created_at,
                sender=SocietyMemberAccountRead(
                    account_id=profile.account_id,
                    display_name=profile.display_name,
                    avatar_url=profile.avatar_url,
                ),
            )
        )
    return results


def _build_cursor_clause(
    cursor: str | None,
    timestamp_col,
    id_col,
    *,
    ascending: bool = False,
):
    if cursor is None:
        return None
    cursor_ts, cursor_id = decode_cursor(cursor)
    if ascending:
        return or_(
            timestamp_col > cursor_ts,
            and_(timestamp_col == cursor_ts, id_col > cursor_id),
        )
    return or_(
        timestamp_col < cursor_ts,
        and_(timestamp_col == cursor_ts, id_col < cursor_id),
    )


def _encode_next_cursor(items, has_next: bool, timestamp_attr: str) -> str | None:
    if not has_next or not items:
        return None
    last_item = items[-1]
    return encode_cursor(getattr(last_item, timestamp_attr), last_item.id)


def create_society(
    db: Session,
    current_account: Account,
    payload: SocietyCreate,
) -> SocietyRead:
    if repository.get_society_by_name_ci(db, payload.name) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Society name already exists",
        )

    society = repository.create_society_with_owner(
        db,
        Society(
            name=payload.name,
            description=payload.description,
            is_public=payload.is_public,
            owner_id=current_account.id,
        ),
        current_account.id,
    )
    return SocietyRead(
        id=society.id,
        name=society.name,
        description=society.description,
        is_public=society.is_public,
        owner_id=society.owner_id,
        member_count=1,
        post_count=0,
        my_role=SocietyRole.owner,
        created_at=society.created_at,
        updated_at=society.updated_at,
    )


def list_societies(
    db: Session,
    current_account_id: int,
    q: str | None,
    cursor: str | None,
    limit: int,
    public_only: bool = False,
) -> PaginatedSocieties:
    cursor_clause = _build_cursor_clause(cursor, Society.created_at, Society.id)
    societies, has_next = repository.get_societies_page(
        db,
        q,
        cursor_clause,
        limit,
        public_only,
    )
    return PaginatedSocieties(
        societies=_build_society_reads(db, societies, current_account_id),
        cursor=_encode_next_cursor(societies, has_next, "created_at"),
    )


def list_my_societies(
    db: Session,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedSocieties:
    cursor_clause = _build_cursor_clause(cursor, Society.created_at, Society.id)
    societies, has_next = repository.get_my_societies_page(
        db,
        current_account_id,
        cursor_clause,
        limit,
    )
    return PaginatedSocieties(
        societies=_build_society_reads(db, societies, current_account_id),
        cursor=_encode_next_cursor(societies, has_next, "created_at"),
    )


def get_society(
    db: Session,
    society_id: int,
    current_account_id: int,
) -> SocietyRead:
    society = _require_society(db, society_id)
    if not society.is_public and repository.get_member(db, society_id, current_account_id) is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must be a member of this private society to view it",
        )
    return _build_society_reads(db, [society], current_account_id)[0]


def update_society(
    db: Session,
    society_id: int,
    current_account: Account,
    payload: SocietyUpdate,
) -> SocietyRead:
    society = _require_society(db, society_id)
    member = _require_roles(
        db,
        society_id,
        current_account.id,
        {SocietyRole.owner, SocietyRole.moderator},
    )

    update_data = payload.model_dump(exclude_unset=True)
    if "is_public" in update_data and member.role != SocietyRole.owner:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the society owner can change visibility",
        )
    if "name" in update_data:
        existing = repository.get_society_by_name_ci(
            db,
            update_data["name"],
            exclude_id=society_id,
        )
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Society name already exists",
            )
        society.name = update_data["name"]
    if "description" in update_data:
        society.description = update_data["description"]
    if "is_public" in update_data:
        society.is_public = update_data["is_public"]

    society.updated_at = time_now()
    society = repository.save_society(db, society)
    return _build_society_reads(db, [society], current_account.id)[0]


def delete_society(
    db: Session,
    society_id: int,
    current_account: Account,
) -> None:
    society = _require_society(db, society_id)
    if not _is_global_admin(db, current_account):
        _require_roles(db, society_id, current_account.id, {SocietyRole.owner})
    repository.delete_society(db, society)


def join_society(
    db: Session,
    society_id: int,
    current_account_id: int,
) -> SocietyMemberRead:
    society = _require_society(db, society_id)
    if not society.is_public:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This society is private; ask an owner or moderator to add you",
        )
    if repository.get_member(db, society_id, current_account_id) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Already a member of this society",
        )

    member = repository.save_member(
        db,
        SocietyMember(
            society_id=society_id,
            account_id=current_account_id,
            role=SocietyRole.member,
        ),
    )
    return _build_member_reads(db, [member])[0]


def leave_society(
    db: Session,
    society_id: int,
    current_account_id: int,
) -> None:
    _require_society(db, society_id)
    member = repository.get_member(db, society_id, current_account_id)
    if member is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Membership not found",
        )
    if member.role == SocietyRole.owner:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Society owner cannot leave without transferring ownership or deleting the society",
        )
    repository.delete_member(db, member)


def list_members(
    db: Session,
    society_id: int,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedSocietyMembers:
    society = _require_society(db, society_id)
    if not society.is_public:
        _require_membership(db, society_id, current_account_id)

    cursor_clause = _build_cursor_clause(
        cursor,
        SocietyMember.joined_at,
        SocietyMember.id,
        ascending=True,
    )
    members, has_next = repository.get_members_page(db, society_id, cursor_clause, limit)
    return PaginatedSocietyMembers(
        members=_build_member_reads(db, members),
        cursor=_encode_next_cursor(members, has_next, "joined_at"),
    )


def add_member(
    db: Session,
    society_id: int,
    current_account_id: int,
    payload: SocietyMemberAdd,
) -> SocietyMemberRead:
    _require_society(db, society_id)
    actor = _require_roles(
        db,
        society_id,
        current_account_id,
        {SocietyRole.owner, SocietyRole.moderator},
    )
    if payload.role == SocietyRole.owner:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot add a member directly as owner",
        )
    if payload.role == SocietyRole.moderator and actor.role != SocietyRole.owner:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the society owner can add a moderator",
        )
    if repository.get_account(db, payload.account_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )
    if repository.get_member(db, society_id, payload.account_id) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User is already a member of this society",
        )

    member = repository.save_member(
        db,
        SocietyMember(
            society_id=society_id,
            account_id=payload.account_id,
            role=payload.role,
        ),
    )
    return _build_member_reads(db, [member])[0]


def update_member_role(
    db: Session,
    society_id: int,
    target_account_id: int,
    current_account_id: int,
    payload: SocietyMemberRoleUpdate,
) -> SocietyMemberRead:
    society = _require_society(db, society_id)
    actor = _require_roles(db, society_id, current_account_id, {SocietyRole.owner})

    target = repository.get_member(db, society_id, target_account_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found",
        )

    if target_account_id == current_account_id and payload.role != SocietyRole.owner:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot demote yourself; transfer ownership to another member first",
        )

    if payload.role == SocietyRole.owner:
        if target_account_id == current_account_id:
            return _build_member_reads(db, [target])[0]
        updated = repository.transfer_ownership(db, society, actor, target)
        return _build_member_reads(db, [updated])[0]

    target.role = payload.role
    updated = repository.save_member(db, target)
    return _build_member_reads(db, [updated])[0]


def remove_member(
    db: Session,
    society_id: int,
    target_account_id: int,
    current_account_id: int,
) -> None:
    _require_society(db, society_id)
    actor = _require_roles(
        db,
        society_id,
        current_account_id,
        {SocietyRole.owner, SocietyRole.moderator},
    )
    if target_account_id == current_account_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Use the leave endpoint to leave the society",
        )

    target = repository.get_member(db, society_id, target_account_id)
    if target is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found",
        )
    if target.role == SocietyRole.owner:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot remove the society owner",
        )
    if actor.role == SocietyRole.moderator and target.role != SocietyRole.member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Moderators can only remove regular members",
        )

    repository.delete_member(db, target)


def create_society_post(
    db: Session,
    society_id: int,
    current_account_id: int,
    payload: PostCreate,
) -> PostRead:
    _require_society(db, society_id)
    _require_membership(db, society_id, current_account_id)

    profile = repository.get_profile(db, current_account_id)
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found",
        )

    depth = PostDepth.POST
    if payload.parent_id is not None:
        depth, _ = resolve_parent_post(
            db,
            payload.parent_id,
            current_account_id,
            society_id=society_id,
        )

    new_post = Post(
        account_id=current_account_id,
        society_id=society_id,
        parent_id=payload.parent_id,
        depth=depth,
        content=payload.content,
    )
    if payload.file is not None:
        path = save_post_image(payload.file)
        new_post.attachment = UploadedFile(path=str(path))

    new_post = repository.save_post(db, new_post)
    return PostRead(
        id=new_post.id,
        content=new_post.content,
        created_at=new_post.created_at,
        attachment_url=new_post.attachment_url,
        author=PostAuthorRead(
            account_id=profile.account_id,
            display_name=profile.display_name,
            avatar_url=profile.avatar_url,
        ),
        like_count=0,
        comment_count=0,
        liked_by_me=False,
        bookmarked_by_me=False,
        society_id=society_id,
        parent_id=new_post.parent_id,
        depth=new_post.depth,
    )


def list_society_posts(
    db: Session,
    society_id: int,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedPosts:
    society = _require_society(db, society_id)
    if not society.is_public:
        _require_membership(db, society_id, current_account_id)

    statement = repository.list_society_posts_statement(society_id)
    return paginate_posts(db, statement, current_account_id, cursor, limit)


def update_society_post(
    db: Session,
    society_id: int,
    post_id: int,
    current_account_id: int,
    payload: SocietyPostUpdate,
) -> PostRead:
    _require_society(db, society_id)
    member = _require_membership(db, society_id, current_account_id)

    post = repository.get_society_post(db, society_id, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )
    if post.account_id != current_account_id and member.role not in {
        SocietyRole.owner,
        SocietyRole.moderator,
    }:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot update another member's post",
        )

    post.content = payload.content
    post = repository.save_post(db, post)
    return build_post_reads(db, [post], current_account_id)[0]


def delete_society_post(
    db: Session,
    society_id: int,
    post_id: int,
    current_account: Account,
) -> None:
    _require_society(db, society_id)
    post = repository.get_society_post(db, society_id, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found",
        )

    if post.account_id != current_account.id and not _is_global_admin(db, current_account):
        member = _require_membership(db, society_id, current_account.id)
        if member.role not in {SocietyRole.owner, SocietyRole.moderator}:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You cannot delete another member's post",
            )

    repository.delete_post(db, post)


def send_chat_message(
    db: Session,
    society_id: int,
    current_account_id: int,
    payload: SocietyMessageCreate,
) -> SocietyMessageRead:
    _require_society(db, society_id)
    _require_membership(db, society_id, current_account_id)

    message = repository.save_message(
        db,
        SocietyMessage(
            society_id=society_id,
            sender_id=current_account_id,
            content=payload.content,
        ),
    )
    return _build_message_reads(db, [message])[0]


def list_chat_messages(
    db: Session,
    society_id: int,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedSocietyMessages:
    _require_society(db, society_id)
    _require_membership(db, society_id, current_account_id)

    cursor_clause = _build_cursor_clause(
        cursor,
        SocietyMessage.created_at,
        SocietyMessage.id,
    )
    messages, has_next = repository.get_messages_page(db, society_id, cursor_clause, limit)
    return PaginatedSocietyMessages(
        messages=_build_message_reads(db, messages),
        cursor=_encode_next_cursor(messages, has_next, "created_at"),
    )


def delete_chat_message(
    db: Session,
    society_id: int,
    message_id: int,
    current_account_id: int,
) -> None:
    _require_society(db, society_id)
    member = _require_membership(db, society_id, current_account_id)

    message = repository.get_message(db, society_id, message_id)
    if message is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found",
        )
    if message.sender_id != current_account_id and member.role not in {
        SocietyRole.owner,
        SocietyRole.moderator,
    }:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot delete another member's message",
        )

    repository.delete_message(db, message)
