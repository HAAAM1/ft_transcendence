from fastapi import APIRouter

from ft_transcendence.models.friendship import FriendshipCreate, FriendshipRead, FrienshipStatus


router = APIRouter(prefix="/friendships", tags=["friendships"])


@router.post("", response_model=FriendshipRead, status_code=201)
def send_friend_request(friendship: FriendshipCreate) -> FriendshipRead:
    """Send a friend request to another user.

    The authenticated user becomes the requester; status defaults to pending.
    """
    pass


@router.get("", response_model=list[FriendshipRead])
def get_friendships(
    status: FrienshipStatus | None = None, limit: int = 50, offset: int = 0
) -> list[FriendshipRead]:
    """List friendships for the authenticated user.

    Optionally filter by status (pending, accepted, rejected, blocked).
    """
    pass


@router.patch("/{addressee_id}", response_model=FriendshipRead)
def update_friendship_status(
    addressee_id: str, status: FrienshipStatus
) -> FriendshipRead:
    """Update the status of a friendship (accept, reject, block)."""
    pass


@router.delete("/{addressee_id}", status_code=204)
def delete_friendship(addressee_id: str) -> None:
    """Remove a friendship or withdraw a pending request."""
    pass
