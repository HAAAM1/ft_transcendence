<<<<<<< HEAD
from fastapi import APIRouter, Query

from ft_transcendence.models.friendship import (
    FriendshipCreate,
    FriendshipRead,
    PaginatedFriendships,
)

=======
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_, or_
from sqlmodel import Session, select

from ft_transcendence.database import get_db
from ft_transcendence.models.account import Account
from ft_transcendence.models.friendship import (
    Friendship,
    FriendshipCreate,
    FriendshipRead,
    FriendshipStatus,
    PaginatedFriendships,
)
from ft_transcendence.routers.accounts import decode_cursor, encode_cursor
from ft_transcendence.utils.security import get_current_account
>>>>>>> integration/backend-router

router = APIRouter(prefix="/friendships", tags=["friendships"])


@router.post("", response_model=FriendshipRead, status_code=201)
<<<<<<< HEAD
def send_friend_request(friendship: FriendshipCreate) -> FriendshipRead:
    """Send a friend request to another user.

    The authenticated user becomes the requester; status defaults to pending.
    """
    pass
=======
def send_friend_request(
    friendship: FriendshipCreate,
    current_account: Account = Depends(get_current_account),
    db: Session = Depends(get_db),
) -> FriendshipRead:

    addressee = db.get(Account, friendship.addressee_id)
    if addressee is None:
        raise HTTPException(
            status_code=404,
            detail="Account not found",
        )

    if current_account.id == friendship.addressee_id:
        raise HTTPException(
            status_code=400,
            detail="Cannot send friend request to yourself",
        )
    statement = select(Friendship).where(
        or_(
            (
                (Friendship.requester_id == current_account.id)
                & (Friendship.addressee_id == friendship.addressee_id)
            ),
            (
                (Friendship.requester_id == friendship.addressee_id)
                & (Friendship.addressee_id == current_account.id)
            ),
        )
    )
    existing_friendship = db.exec(statement).first()
    if existing_friendship is not None:
        raise HTTPException(
            status_code=409,
            detail="Friendship request already exists",
        )
    new_friendship = Friendship(
        requester_id=current_account.id,
        addressee_id=friendship.addressee_id,
    )
    db.add(new_friendship)
    db.commit()
    db.refresh(new_friendship)
    return new_friendship
>>>>>>> integration/backend-router


@router.get("", response_model=PaginatedFriendships)
def get_friendships(
    cursor: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
<<<<<<< HEAD
) -> PaginatedFriendships:
    """List accepted friendships for the authenticated account."""
    pass

=======
    current_account: Account = Depends(get_current_account),
    db: Session = Depends(get_db),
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
>>>>>>> integration/backend-router

@router.get("/requests/sent", response_model=PaginatedFriendships)
def get_sent_friend_requests(
    cursor: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
<<<<<<< HEAD
) -> PaginatedFriendships:
    """List pending friend requests sent by the authenticated account."""
    pass


@router.get("/requests/received", response_model=PaginatedFriendships)
def get_received_friend_requests(
    cursor: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
) -> PaginatedFriendships:
    """List pending friend requests sent to the authenticated account."""
    pass


@router.post("/{friendship_id}/accept", response_model=FriendshipRead)
def accept_friend_request(friendship_id: str) -> FriendshipRead:
    """Accept a pending friend request sent to the authenticated account."""
    pass


@router.delete("/{friendship_id}", status_code=204)
def delete_friendship(friendship_id: str) -> None:
    """Reject, withdraw, or remove a friendship."""
    pass
=======
    current_account: Account = Depends(get_current_account),
    db: Session = Depends(get_db)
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
    cursor: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    current_account: Account = Depends(get_current_account),
    db: Session = Depends(get_db),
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
    friendship_id: str,
    current_account = Depends(get_current_account),
    db : Session = Depends(get_db)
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
    friendship_id: str,
    current_account: Account = Depends(get_current_account),
    db: Session  = Depends(get_db) 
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
>>>>>>> integration/backend-router
