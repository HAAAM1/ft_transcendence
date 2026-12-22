from datetime import UTC
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_, or_
from sqlmodel import select

from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor
from ft_transcendence.app.common.types import TrimmedStr
from ft_transcendence.app.core.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.app.features.events.hub import hub
from ft_transcendence.app.features.friends.model import Friendship
from ft_transcendence.app.features.friends.schema import (
    FriendshipCreate,
    FriendshipDirection,
    FriendshipRead,
    FriendshipSort,
    FriendshipStatus,
    PaginatedFriendships,
)
from ft_transcendence.app.features.friends.service import (
    dismiss_request_notification,
)
from ft_transcendence.app.features.friends.service import (
    send_friend_request as create_friendship_request,
)
from ft_transcendence.app.features.notifications.service import notify
from ft_transcendence.app.features.profiles.model import Profile

router = APIRouter(prefix="/friendships", tags=["friendships"])


def _get_profile(db: SessionDep, account_id: int) -> Profile:
    profile = db.get(Profile, account_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@router.post("", response_model=FriendshipRead, status_code=201)
def send_friend_request(
    friendship: FriendshipCreate,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("friendships.create"))],
) -> FriendshipRead:
    profile = _get_profile(db, friendship.addressee_id)
    created = create_friendship_request(db, current_account.id, friendship)
    return FriendshipRead.model_validate(created, update={"profile": profile})


def _paginate_friendships(
    db: SessionDep,
    statement,
    cursor: str | None,
    limit: int,
    sort: FriendshipSort = FriendshipSort.asc,
) -> PaginatedFriendships:
    if cursor is not None:
        cursor_created_at, cursor_id = decode_cursor(cursor)
        if sort == FriendshipSort.desc:
            statement = statement.where(
                or_(
                    Friendship.created_at < cursor_created_at,
                    and_(
                        Friendship.created_at == cursor_created_at,
                        Friendship.id < cursor_id,
                    ),
                )
            )
        else:
            statement = statement.where(
                or_(
                    Friendship.created_at > cursor_created_at,
                    and_(
                        Friendship.created_at == cursor_created_at,
                        Friendship.id > cursor_id,
                    ),
                )
            )
    if sort == FriendshipSort.desc:
        statement = statement.order_by(
            Friendship.created_at.desc(), Friendship.id.desc()
        )
    else:
        statement = statement.order_by(Friendship.created_at, Friendship.id)

    friendships = db.exec(statement.limit(limit + 1)).all()
    has_next = len(friendships) > limit
    friendships = friendships[:limit]
    next_cursor = None

    if has_next:
        last_friendship, _ = friendships[-1]
        # Friendship timestamps are stored without a timezone, but cursors require one.
        created_at = last_friendship.created_at
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=UTC)
        next_cursor = encode_cursor(created_at, last_friendship.id)

    results = []
    for friendship, profile in friendships:
        request = FriendshipRead.model_validate(friendship, update={"profile": profile})
        request.profile.friendship_status = friendship.status
        if friendship.status == FriendshipStatus.pending:
            if friendship.addressee_id == profile.account_id:
                request.profile.friendship_direction = FriendshipDirection.sent
            else:
                request.profile.friendship_direction = FriendshipDirection.received
        results.append(request)

    return PaginatedFriendships(friendships=results, next_cursor=next_cursor)


@router.get("", response_model=PaginatedFriendships)
def get_friendships(
    current_account: CurrentAccountDep,
    db: SessionDep,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> PaginatedFriendships:
    statement = (
        select(Friendship, Profile)
        .join(
            Profile,
            and_(
                Profile.account_id.in_(
                    [Friendship.requester_id, Friendship.addressee_id]
                ),
                Profile.account_id != current_account.id,
            ),
        )
        .where(
            and_(
                or_(
                    Friendship.requester_id == current_account.id,
                    Friendship.addressee_id == current_account.id,
                ),
                Friendship.status == FriendshipStatus.accepted,
            )
        )
    )
    return _paginate_friendships(db, statement, cursor, limit)


@router.get("/requests/search", response_model=PaginatedFriendships)
def search_friend_requests(
    current_account: CurrentAccountDep,
    db: SessionDep,
    display_name: TrimmedStr | None = None,
    status: FriendshipStatus = FriendshipStatus.pending,
    sort: FriendshipSort = FriendshipSort.asc,
    direction: FriendshipDirection | None = None,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> PaginatedFriendships:
    """Search requests by status, display name and direction, sorted by creation date."""
    statement = (
        select(Friendship, Profile)
        .join(
            Profile,
            and_(
                Profile.account_id.in_(
                    [Friendship.requester_id, Friendship.addressee_id]
                ),
                Profile.account_id != current_account.id,
            ),
        )
        .where(
            and_(
                or_(
                    Friendship.requester_id == current_account.id,
                    Friendship.addressee_id == current_account.id,
                ),
                Friendship.status == status,
            )
        )
    )
    if direction == FriendshipDirection.sent:
        statement = statement.where(Friendship.requester_id == current_account.id)
    elif direction == FriendshipDirection.received:
        statement = statement.where(Friendship.addressee_id == current_account.id)
    if display_name:
        statement = statement.where(
            Profile.display_name.icontains(display_name, autoescape=True)
        )
    return _paginate_friendships(db, statement, cursor, limit, sort)


@router.get("/requests/sent", response_model=PaginatedFriendships)
def get_sent_friend_requests(
    current_account: CurrentAccountDep,
    db: SessionDep,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> PaginatedFriendships:
    statement = (
        select(Friendship, Profile)
        .join(Profile, Profile.account_id == Friendship.addressee_id)
        .where(
            and_(
                Friendship.requester_id == current_account.id,
                Friendship.status == FriendshipStatus.pending,
            )
        )
    )
    return _paginate_friendships(db, statement, cursor, limit)


@router.get("/requests/received", response_model=PaginatedFriendships)
def get_received_requests(
    current_account: CurrentAccountDep,
    db: SessionDep,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> PaginatedFriendships:
    statement = (
        select(Friendship, Profile)
        .join(Profile, Profile.account_id == Friendship.requester_id)
        .where(
            and_(
                Friendship.addressee_id == current_account.id,
                Friendship.status == FriendshipStatus.pending,
            )
        )
    )
    return _paginate_friendships(db, statement, cursor, limit)


@router.post("/{friendship_id}/accept", response_model=FriendshipRead)
def accept_friend_request(
    friendship_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
) -> FriendshipRead:

    statement = select(Friendship).where(
        and_(
            Friendship.id == friendship_id,
            Friendship.addressee_id == current_account.id,
            Friendship.status == FriendshipStatus.pending,
        )
    )
    friendship = db.exec(statement.with_for_update()).first()
    if friendship is None:
        raise HTTPException(status_code=404, detail="Friend request not found")
    profile = _get_profile(db, friendship.requester_id)
    dismiss_request_notification(db, friendship)
    friendship.status = FriendshipStatus.accepted
    notify(
        db, friendship.requester_id, "friend_accepted",
        current_account.profile.display_name, "Accepted your friend request.",
        actor_id=current_account.id,
    )
    hub.update_friendship(str(current_account.id), str(friendship.requester_id), accepted=True)

    return FriendshipRead.model_validate(friendship, update={"profile": profile})


@router.delete("/{friendship_id}", status_code=204)
def delete_friendship(
    friendship_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    pending_only: bool = False,
) -> None:
    statement = select(Friendship).where(
        and_(
            Friendship.id == friendship_id,
            or_(
                Friendship.requester_id == current_account.id,
                Friendship.addressee_id == current_account.id,
            ),
        )
    )
    if pending_only:
        statement = statement.where(Friendship.status == FriendshipStatus.pending)
    friendship = db.exec(statement.with_for_update()).first()
    if friendship is None:
        raise HTTPException(status_code=404, detail="Friend request not found")
    was_accepted = friendship.status == FriendshipStatus.accepted
    if not was_accepted:
        dismiss_request_notification(db, friendship)
    other_id = friendship.requester_id
    if other_id == current_account.id:
        other_id = friendship.addressee_id
    db.delete(friendship)
    db.commit()
    if was_accepted:
        hub.update_friendship(str(current_account.id), str(other_id), accepted=False)
    hub.publish([str(other_id)], "friendship_changed", {})
