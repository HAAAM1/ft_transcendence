from fastapi import APIRouter
from sqlmodel import SQLModel

from datetime import datetime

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