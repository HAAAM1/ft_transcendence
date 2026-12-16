from fastapi import APIRouter, Query
from sqlmodel import SQLModel, select, func

from datetime import datetime
from typing import Annotated

from ft_transcendence.dependencies import CurrentAccountDep, SessionDep
from ft_transcendence.models.notification import Notification

notification_router = APIRouter(
    prefix="/notifications",
    tags=["notifications"],
)

class NotificationRead(SQLModel):
    id: int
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
    cursor: int | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedNotifications:
    
    stmt = select(Notification).where(
        Notification.user_id == account.id
    )

    if unread_only:
        stmt = stmt.where(Notification.is_read == False)
    if cursor is not None:
        stmt = stmt.where(Notification.id < cursor)
    
    rows = db.exec(
        stmt.order_by(Notification.id.desc()).limit(limit + 1)
    ).all()

    has_next = len(rows) > limit
    rows = rows[:limit]

    return PaginatedNotifications(
        notifications=rows,
        next_cursor=rows[-1].id if has_next else None
    )

@notification_router.get("/unread-count")
def unread_count(
    account: CurrentAccountDep,
    db: SessionDep
) -> dict[str, int]:

    count = db.exec(
        select(func.count())
        .select_from(Notification)
        .where(
            Notification.user_id == account.id,
            Notification.is_read == False
        )
    ).one()

    return {"unread": count}