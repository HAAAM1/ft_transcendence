from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from sqlmodel import SQLModel, func, select

from ft_transcendence.app.core.dependencies import CurrentAccountDep, SessionDep
from ft_transcendence.app.features.notifications.model import Notification

notification_router = APIRouter(
    prefix="/notifications",
    tags=["notifications"],
)


class NotificationRead(SQLModel):
    id: int
    actor_id: int | None = None
    target_id: int | None = None
    type: str
    title: str
    message: str
    is_read: bool
    creation_date: datetime


class PaginatedNotifications(SQLModel):
    notifications: list[NotificationRead]
    next_cursor: int | None


@notification_router.get("", response_model=PaginatedNotifications)
def list_notifications(
    account: CurrentAccountDep,
    db: SessionDep,
    unread_only: bool = False,
    profile_visits_only: bool = False,
    cursor: int | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedNotifications:

    stmt = select(Notification).where(Notification.user_id == account.id)

    if unread_only:
        stmt = stmt.where(Notification.is_read.is_(False))
    if profile_visits_only:
        stmt = stmt.where(Notification.type == "profile_visit")
    if cursor is not None:
        stmt = stmt.where(Notification.id < cursor)

    rows = db.exec(stmt.order_by(Notification.id.desc()).limit(limit + 1)).all()

    has_next = len(rows) > limit
    rows = rows[:limit]

    return PaginatedNotifications(
        notifications=[NotificationRead.model_validate(row) for row in rows],
        next_cursor=rows[-1].id if has_next else None,
    )


@notification_router.get("/unread-count")
def unread_count(account: CurrentAccountDep, db: SessionDep) -> dict[str, int]:

    count = db.exec(
        select(func.count())
        .select_from(Notification)
        .where(Notification.user_id == account.id, Notification.is_read.is_(False))
    ).one()

    return {"unread": count}


def _get_own(db: SessionDep, account_id: int, notification_id: int) -> Notification:

    notification = db.exec(
        select(Notification).where(
            Notification.id == notification_id, Notification.user_id == account_id
        )
    ).first()

    if notification is None:
        raise HTTPException(status_code=404, detail="Notification not found")

    return notification


@notification_router.post("/{notification_id}/read", response_model=NotificationRead)
def mark_read(
    notification_id: int, account: CurrentAccountDep, db: SessionDep
) -> Notification:

    notification = _get_own(db, account.id, notification_id)

    notification.is_read = True

    db.commit()
    db.refresh(notification)

    return notification


@notification_router.post("/read-all")
def mark_all_read(account: CurrentAccountDep, db: SessionDep) -> dict[str, int]:

    rows = db.exec(
        select(Notification).where(
            Notification.user_id == account.id, Notification.is_read.is_(False)
        )
    ).all()

    for notification in rows:
        notification.is_read = True

    db.commit()

    return {"updated": len(rows)}


@notification_router.delete("/{notification_id}", status_code=204)
def delete_notification(
    notification_id: int,
    account: CurrentAccountDep,
    db: SessionDep,
) -> None:

    notification = _get_own(db, account.id, notification_id)

    db.delete(notification)
    db.commit()
