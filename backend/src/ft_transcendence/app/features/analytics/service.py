from datetime import date, datetime, time, timedelta

from sqlalchemy import func
from sqlmodel import Session, select

from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.features.analytics.schemas import (
    ActivityInsights,
    ActivitySummary,
    DailyActivity,
)
from ft_transcendence.app.features.likes.model import PostLike
from ft_transcendence.app.features.posts.model import Post


def get_daily_activity(db: Session, account_id: int) -> list[DailyActivity]:
    today = time_now().date()
    start_date = today - timedelta(days=6)
    start_at = datetime.combine(start_date, time.min)
    end_at = datetime.combine(today + timedelta(days=1), time.min)
    daily_activity: dict[date, dict[str, int]] = {}
    for day_offset in range(7):
        activity_date = start_date + timedelta(days=day_offset)
        daily_activity[activity_date] = {"posts": 0, "likes": 0, "comments": 0}

    post_date = func.date(Post.created_at)
    post_statement = (
        select(post_date, func.count(Post.id))
        .where(
            Post.account_id == account_id,
            Post.parent_id.is_(None),
            Post.created_at >= start_at,
            Post.created_at < end_at,
        )
        .group_by(post_date)
    )
    
    post_counts = {
        date.fromisoformat(str(activity_date)): count
        for activity_date, count in db.exec(post_statement).all()
    }

    like_date = func.date(PostLike.created_at)
    like_statement = (
        select(like_date, func.count(PostLike.id))
        .where(
            PostLike.account_id == account_id,
            PostLike.created_at >= start_at,
            PostLike.created_at < end_at,
        )
        .group_by(like_date)
    )
    like_counts = {
        date.fromisoformat(str(activity_date)): count
        for activity_date, count in db.exec(like_statement).all()
    }

    comment_date = func.date(Post.created_at)
    comment_statement = (
        select(comment_date, func.count(Post.id))
        .where(
            Post.account_id == account_id,
            Post.parent_id.is_not(None),
            Post.created_at >= start_at,
            Post.created_at < end_at,
        )
        .group_by(comment_date)
    )
    comment_counts = {
        date.fromisoformat(str(activity_date)): count
        for activity_date, count in db.exec(comment_statement).all()
    }

    for activity_date, count in post_counts.items():
        daily_activity[activity_date]["posts"] = count
    for activity_date, count in like_counts.items():
        daily_activity[activity_date]["likes"] = count
    for activity_date, count in comment_counts.items():
        daily_activity[activity_date]["comments"] = count

    daily_results: list[DailyActivity] = []
    for activity_date, counts in daily_activity.items():
        posts = counts["posts"]
        likes = counts["likes"]
        comments = counts["comments"]
        daily_results.append(
            DailyActivity(
                date=activity_date,
                posts=posts,
                likes=likes,
                comments=comments,
                total=posts + likes + comments,
            )
        )

    return daily_results


def get_activity_summary(daily_activity: list[DailyActivity]) -> ActivitySummary:
    posts = sum(day.posts for day in daily_activity)
    likes = sum(day.likes for day in daily_activity)
    comments = sum(day.comments for day in daily_activity)

    return ActivitySummary(
        posts_created=posts,
        likes_given=likes,
        comments_written=comments,
        total_activities=posts + likes + comments,
    )


def get_activity_insights(
    daily_activity: list[DailyActivity],
    summary: ActivitySummary,
) -> ActivityInsights:
    active_days = 0
    most_active_day = None
    highest_daily_total = 0

    for activity in daily_activity:
        if activity.total > 0:
            active_days += 1
            if activity.total > highest_daily_total:
                highest_daily_total = activity.total
                most_active_day = activity.date

    if active_days == 0:
        return ActivityInsights(
            most_active_day=None,
            most_frequent_activity=None,
            active_days=0,
        )

    if (
        summary.posts_created >= summary.likes_given
        and summary.posts_created >= summary.comments_written
    ):
        most_frequent_activity = "posts"
    elif summary.likes_given >= summary.comments_written:
        most_frequent_activity = "likes"
    else:
        most_frequent_activity = "comments"

    return ActivityInsights(
        most_active_day=most_active_day,
        most_frequent_activity=most_frequent_activity,
        active_days=active_days,
    )
