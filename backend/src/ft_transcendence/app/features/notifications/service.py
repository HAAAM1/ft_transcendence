from sqlmodel import Session

from ft_transcendence.app.features.events.hub import hub
from ft_transcendence.app.features.notifications.model import Notification


def notify(
    db: Session, recipient_id: int, type: str, title: str, message: str,
    actor_id: int | None = None,
    target_id: int | None = None,
    conversation_id: int | None = None,
) -> Notification:
    notification = Notification(
        user_id=recipient_id, actor_id=actor_id, target_id=target_id,
        conversation_id=conversation_id,
        type=type, title=title, message=message
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)
    hub.publish(
        [str(recipient_id)],
        "notification",
        {
            "id": notification.id,
            "actor_id": notification.actor_id,
            "target_id": notification.target_id,
            "conversation_id": notification.conversation_id,
            "type": notification.type,
            "title": notification.title,
            "message": notification.message,
            "is_read": notification.is_read,
            "creation_date": notification.creation_date.isoformat(),
        },
    )
    return notification
