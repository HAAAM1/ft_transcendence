from fastapi import HTTPException
from sqlmodel import Session, delete

from ft_transcendence.app.features.friends import repository
from ft_transcendence.app.features.friends.model import Friendship
from ft_transcendence.app.features.friends.schema import FriendshipCreate
from ft_transcendence.app.features.notifications.model import Notification
from ft_transcendence.app.features.notifications.service import notify


def send_friend_request(
    db: Session,
    requester_id: int,
    request: FriendshipCreate,
) -> Friendship:
    addressee = repository.get_account(db, request.addressee_id)
    if addressee is None:
        raise HTTPException(status_code=404, detail="Account not found")

    if requester_id == request.addressee_id:
        raise HTTPException(status_code=400, detail="Cannot send friend request to yourself")

    if repository.get_between_accounts(db, requester_id, request.addressee_id) is not None:
        raise HTTPException(status_code=409, detail="Friendship request already exists")

    friendship = Friendship(
        requester_id=requester_id,
        addressee_id=request.addressee_id,
    )
    requester = repository.get_account(db, requester_id)
    db.add(friendship)
    # notify commits both the request and its notification together.
    notify(
        db, request.addressee_id, "friend_request",
        requester.profile.display_name, "Sent you a friend request.",
        actor_id=requester_id,
    )
    return friendship


def dismiss_request_notification(db: Session, friendship: Friendship) -> None:
    db.exec(
        delete(Notification).where(
            Notification.user_id == friendship.addressee_id,
            Notification.actor_id == friendship.requester_id,
            Notification.type == "friend_request",
        )
    )
