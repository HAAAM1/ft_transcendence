from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_, or_
from sqlmodel import select , func

from ft_transcendence.app.core.dependencies import (
    CurrentAccountDep,
    SessionDep,
    require_permission,
)
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.friends.model import Friendship
from ft_transcendence.app.features.friends.schema import FriendshipCreate, FriendshipRead, FriendshipStatus, PaginatedFriendships
from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor
from ft_transcendence.app.features.friends.service import send_friend_request as create_friendship_request

router = APIRouter(prefix="/friendships", tags=["friendships"])


@router.post("", response_model=FriendshipRead, status_code=201)
def send_friend_request(
    friendship: FriendshipCreate,
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("friendships.create"))],
) -> FriendshipRead:
    return create_friendship_request(db, current_account.id, friendship)


@router.get("", response_model=PaginatedFriendships)
def get_friendships(
    current_account: CurrentAccountDep,
    db: SessionDep,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> PaginatedFriendships:

    if cursor is not None:
        cursor_created_at, cursor_id = decode_cursor(cursor)

    statement = select(Friendship).where(
        and_(
            or_(
                Friendship.requester_id == current_account.id,
                Friendship.addressee_id == current_account.id,
            ),
            Friendship.status == FriendshipStatus.accepted,
        )
    )
    if cursor is not None:
        statement = statement.where(
            or_(
                Friendship.created_at > cursor_created_at,
                and_(
                    Friendship.created_at == cursor_created_at,
                    Friendship.id > cursor_id,
                ),
            )
        )
    statement = statement.order_by(
        Friendship.created_at,
        Friendship.id,
    )
    friendships = db.exec(statement.limit(limit + 1)).all()
    has_next = len(friendships) > limit
    friendships = friendships[:limit]

    next_cursor = None
    if has_next:
        last_friendship = friendships[-1]

        next_cursor = encode_cursor(
            last_friendship.created_at,
            last_friendship.id,
        )

    return PaginatedFriendships(
        friendships=friendships,
        next_cursor=next_cursor,
    )

@router.get("/requests/sent", response_model=PaginatedFriendships)
def get_sent_friend_requests(
    current_account: CurrentAccountDep,
    db: SessionDep,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> PaginatedFriendships:

    statement = select(Friendship).where(
        and_(
            Friendship.requester_id == current_account.id,
            Friendship.status == FriendshipStatus.pending
        )
    )
    if cursor is not None:
        cursor_created_at , cursor_id = decode_cursor(cursor)
        statement  = statement.where(
            or_(
                Friendship.created_at > cursor_created_at,
               and_(
                   Friendship.created_at == cursor_created_at,
                   Friendship.id > cursor_id
                ) 
            )
        )
    statement = statement.order_by(
        Friendship.created_at,
        Friendship.id
    )
    friendships = db.exec(statement.limit(limit + 1)).all()
    has_next = len(friendships) > limit
    friendships = friendships[:limit]
    next_cursor = None

    if has_next:
        last_friendship = friendships[-1]
        next_cursor = encode_cursor(
            last_friendship.created_at,
            last_friendship.id
        )

    return PaginatedFriendships(
        friendships=friendships,
        next_cursor=next_cursor
    )

@router.get("/requests/received", response_model=PaginatedFriendships)
def get_received_requests(
    current_account: CurrentAccountDep,
    db: SessionDep,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> PaginatedFriendships:

    statement = select(Friendship).where(
        and_(
            Friendship.addressee_id == current_account.id,
            Friendship.status == FriendshipStatus.pending,
        )
    )

    if cursor is not None:
        cursor_created_at, cursor_id = decode_cursor(cursor)

        statement = statement.where(
            or_(
                Friendship.created_at > cursor_created_at,
                and_(
                    Friendship.created_at == cursor_created_at,
                    Friendship.id > cursor_id,
                ),
            )
        )
        
    statement = statement.order_by(Friendship.created_at, Friendship.id)
    friendships = db.exec(statement.limit(limit + 1)).all()
    has_next = len(friendships) > limit
    friendships = friendships[:limit]

    next_cursor = None
    if has_next:
        last_friendship = friendships[-1]
        next_cursor = encode_cursor(
            last_friendship.created_at, 
            last_friendship.id
        )
    
    return PaginatedFriendships(
        friendships=friendships, 
        next_cursor=next_cursor
    )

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
            Friendship.status == FriendshipStatus.pending
        )
    )
    friendship = db.exec(statement).first()
    if friendship is None:
        raise HTTPException(
            status_code=404,
            detail="Friend request not found"
        )
    friendship.status = FriendshipStatus.accepted
    db.commit()
    db.refresh(friendship)

    return friendship

@router.delete("/{friendship_id}", status_code=204)
def delete_friendship(
    friendship_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
) -> None:
    statement = select(Friendship).where(
        and_(
            Friendship.id == friendship_id,
            or_(
                Friendship.requester_id == current_account.id,
                Friendship.addressee_id == current_account.id,
            )
        )
    )
    friendship = db.exec(statement).first()
    if friendship is None:
        raise HTTPException(
            status_code=404,
            detail="Friend request not found"
        )
    db.delete(friendship)
    db.commit()

@router.get("/count")
def get_friends_count(
    current_account: CurrentAccountDep,
    db: SessionDep,
    _: Annotated[None, Depends(require_permission("friendships.read"))],
) -> dict[str, int]:

    friends_count = db.exec(
        select(func.count(Friendship.id)).where(
            or_(
                Friendship.requester_id == current_account.id,
                Friendship.addressee_id == current_account.id,
            ),
            Friendship.status == FriendshipStatus.accepted,
        )
    ).one()

    return {"friends_count": friends_count}
