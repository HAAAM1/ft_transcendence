from fastapi import HTTPException
from sqlmodel import Session

from ft_transcendence.app.features.friends import repository
from ft_transcendence.app.features.friends.model import Friendship
from ft_transcendence.app.features.friends.schema import FriendshipCreate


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
    db.add(friendship)
    db.commit()
    db.refresh(friendship)
    return friendship
