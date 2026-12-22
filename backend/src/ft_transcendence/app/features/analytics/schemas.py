from datetime import date
from typing import Literal

from sqlmodel import SQLModel


class ActivitySummary(SQLModel):
    posts_created: int
    likes_given: int
    comments_written: int
    total_activities: int


class DailyActivity(SQLModel):
    date: date
    posts: int
    likes: int
    comments: int
    total: int

class ActivityInsights(SQLModel):
    most_active_day: date | None
    most_frequent_activity: Literal["posts", "likes", "comments"] | None
    active_days: int


class AnalyticsResponse(SQLModel):
    summary: ActivitySummary
    daily_activity: list[DailyActivity]
    insights: ActivityInsights
