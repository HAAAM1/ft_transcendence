from fastapi import APIRouter, Query

from ft_transcendence.models.friendship import (
    FriendshipCreate,
    FriendshipRead,
    PaginatedFriendships,
)


router = APIRouter(prefix="/friendships", tags=["friendships"])


@router.post("", response_model=FriendshipRead, status_code=201)
def send_friend_request(friendship: FriendshipCreate) -> FriendshipRead:
    """Send a friend request to another user.

    The authenticated user becomes the requester; status defaults to pending.
    """
    pass


@router.get("", response_model=PaginatedFriendships)
def get_friendships(
    cursor: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
) -> PaginatedFriendships:
    """List accepted friendships for the authenticated account."""
    pass


@router.get("/requests/sent", response_model=PaginatedFriendships)
def get_sent_friend_requests(
    cursor: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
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
