from fastapi import HTTPException, UploadFile, status
from sqlmodel import Session

from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.features.events.hub import hub
from ft_transcendence.app.features.messages import repository
from ft_transcendence.app.features.messages.model import (
    Conversation,
    Message,
    MessageAudio,
)
from ft_transcendence.app.features.messages.schema import MessageCreate
from ft_transcendence.app.features.notifications.service import notify
from ft_transcendence.app.features.profiles.model import Profile
from ft_transcendence.app.features.uploads.service import save_audio


def send_message(
    db: Session, sender_id: int, payload: MessageCreate, audio: UploadFile | None = None
) -> Message:
    recipient = repository.get_account(db, payload.recipient_id)
    if recipient is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipient not found",
        )
    if payload.recipient_id == sender_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot send a message to yourself",
        )

    user1_id = min(sender_id, recipient.id)
    user2_id = max(sender_id, recipient.id)
    conversation = repository.get_conversation(db, user1_id, user2_id)
    if conversation is None:
        conversation = Conversation(user1_id=user1_id, user2_id=user2_id)
        repository.add_conversation(db, conversation)

    message = Message(
        conversation_id=conversation.id,
        sender_id=sender_id,
        content=payload.content,
    )
    if audio is not None:
        message.audio = MessageAudio(filename=save_audio(audio).name)
    conversation.updated_at = time_now()
    saved = repository.save_message(db, message)
    sender_profile = db.get(Profile, sender_id)
    if sender_profile is not None:
        notify(
            db, payload.recipient_id, "message", sender_profile.display_name,
            "Sent you a message.", actor_id=sender_id,
            conversation_id=saved.conversation_id,
        )
    hub.publish([str(payload.recipient_id)], "new_message", {"conversation_id": saved.conversation_id})
    return saved
