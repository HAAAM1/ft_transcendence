from collections.abc import Sequence

from fastapi import HTTPException, status
from sqlmodel import Session

from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.societies import repository
from ft_transcendence.app.features.societies.common import (
    build_cursor_clause,
    encode_next_cursor,
    is_global_admin,
    require_roles,
    require_society,
)
from ft_transcendence.app.features.societies.model import Society, SocietyRole
from ft_transcendence.app.features.societies.schema import (
    PaginatedSocieties,
    SocietyCreate,
    SocietyRead,
    SocietyUpdate,
)


def build_society_reads(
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
) -> PaginatedSocieties:
    cursor_clause = build_cursor_clause(cursor, Society.created_at, Society.id)
    societies, has_next = repository.get_societies_page(db, q, cursor_clause, limit)
    return PaginatedSocieties(
        societies=build_society_reads(db, societies, current_account_id),
        cursor=encode_next_cursor(societies, has_next, "created_at"),
    )


def list_my_societies(
    db: Session,
    current_account_id: int,
    cursor: str | None,
    limit: int,
) -> PaginatedSocieties:
    cursor_clause = build_cursor_clause(cursor, Society.created_at, Society.id)
    societies, has_next = repository.get_my_societies_page(
        db,
        current_account_id,
        cursor_clause,
        limit,
    )
    return PaginatedSocieties(
        societies=build_society_reads(db, societies, current_account_id),
        cursor=encode_next_cursor(societies, has_next, "created_at"),
    )


def get_society(
    db: Session,
    society_id: int,
    current_account_id: int,
) -> SocietyRead:
    society = require_society(db, society_id)
    return build_society_reads(db, [society], current_account_id)[0]


def update_society(
    db: Session,
    society_id: int,
    current_account: Account,
    payload: SocietyUpdate,
) -> SocietyRead:
    society = require_society(db, society_id)
    member = require_roles(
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
    return build_society_reads(db, [society], current_account.id)[0]


def delete_society(
    db: Session,
    society_id: int,
    current_account: Account,
) -> None:
    society = require_society(db, society_id)
    if not is_global_admin(db, current_account):
        require_roles(db, society_id, current_account.id, {SocietyRole.owner})
    repository.delete_society(db, society)
