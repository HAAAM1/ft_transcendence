from collections.abc import Sequence

from fastapi import HTTPException, status
from sqlmodel import Session

from ft_transcendence.app.features.societies import repository
from ft_transcendence.app.features.societies.common import (
    build_cursor_clause,
    encode_next_cursor,
    require_membership,
    require_roles,
    require_society,
)
from ft_transcendence.app.features.societies.model import SocietyMember, SocietyRole
from ft_transcendence.app.features.societies.schema import (
    PaginatedSocietyMembers,
    SocietyMemberAccountRead,
    SocietyMemberAdd,
    SocietyMemberRead,
    SocietyMemberRoleUpdate,
)


def build_member_reads(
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


def join_society(
    db: Session,
    society_id: int,
    current_account_id: int,
) -> SocietyMemberRead:
    society = require_society(db, society_id)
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
    return build_member_reads(db, [member])[0]


def leave_society(
    db: Session,
    society_id: int,
    current_account_id: int,
) -> None:
    require_society(db, society_id)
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
    society = require_society(db, society_id)
    if not society.is_public:
        require_membership(db, society_id, current_account_id)

    cursor_clause = build_cursor_clause(
        cursor,
        SocietyMember.joined_at,
        SocietyMember.id,
        ascending=True,
    )
    members, has_next = repository.get_members_page(db, society_id, cursor_clause, limit)
    return PaginatedSocietyMembers(
        members=build_member_reads(db, members),
        cursor=encode_next_cursor(members, has_next, "joined_at"),
    )


def add_member(
    db: Session,
    society_id: int,
    current_account_id: int,
    payload: SocietyMemberAdd,
) -> SocietyMemberRead:
    require_society(db, society_id)
    actor = require_roles(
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
    return build_member_reads(db, [member])[0]


def update_member_role(
    db: Session,
    society_id: int,
    target_account_id: int,
    current_account_id: int,
    payload: SocietyMemberRoleUpdate,
) -> SocietyMemberRead:
    society = require_society(db, society_id)
    actor = require_roles(db, society_id, current_account_id, {SocietyRole.owner})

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
            return build_member_reads(db, [target])[0]
        updated = repository.transfer_ownership(db, society, actor, target)
        return build_member_reads(db, [updated])[0]

    target.role = payload.role
    updated = repository.save_member(db, target)
    return build_member_reads(db, [updated])[0]


def remove_member(
    db: Session,
    society_id: int,
    target_account_id: int,
    current_account_id: int,
) -> None:
    require_society(db, society_id)
    actor = require_roles(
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
