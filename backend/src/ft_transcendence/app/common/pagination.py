import base64
from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import and_, or_

from ft_transcendence.app.core.exceptions import http_error


def decode_cursor(cursor: str) -> tuple[datetime, int]:
    try:
        decoded = base64.b64decode(
            cursor,
            altchars=b"-_",
            validate=True,
        ).decode()

        created_at_str, item_id_str = decoded.split("|")

        cursor_created_at = datetime.fromisoformat(created_at_str)
        if cursor_created_at.tzinfo is None:
            raise ValueError

        item_id = int(item_id_str)

        return cursor_created_at, item_id
    except ValueError:
        raise http_error(status_code=400, detail="Invalid cursor")


def encode_cursor(created_at: datetime, item_id: int) -> str:
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=UTC)
    value = f"{created_at.isoformat()}|{item_id}"
    return base64.urlsafe_b64encode(value.encode()).decode()


def build_cursor_clause(
    cursor: str | None,
    timestamp_col,
    id_col,
    *,
    ascending: bool = False,
):
    """Build a keyset pagination filter for (timestamp_col, id_col)."""
    if cursor is None:
        return None
    cursor_ts, cursor_id = decode_cursor(cursor)
    if ascending:
        return or_(
            timestamp_col > cursor_ts,
            and_(timestamp_col == cursor_ts, id_col > cursor_id),
        )
    return or_(
        timestamp_col < cursor_ts,
        and_(timestamp_col == cursor_ts, id_col < cursor_id),
    )


def encode_next_cursor(
    items: Sequence[Any],
    has_next: bool,
    timestamp_attr: str = "created_at",
) -> str | None:
    """Encode the next-page cursor from the last item when another page exists."""
    if not has_next or not items:
        return None
    last_item = items[-1]
    return encode_cursor(getattr(last_item, timestamp_attr), last_item.id)


def decode_ranked_cursor(cursor: str) -> tuple[int, datetime, int, datetime]:
    try:
        decoded = base64.b64decode(
            cursor,
            altchars=b"-_",
            validate=True,
        ).decode()
        score_str, created_at_str, item_id_str, window_start_str = decoded.split("|")
        score = int(score_str)
        created_at = datetime.fromisoformat(created_at_str)
        item_id = int(item_id_str)
        window_start = datetime.fromisoformat(window_start_str)
        if score < 0 or created_at.tzinfo is None or window_start.tzinfo is None:
            raise ValueError
        return score, created_at, item_id, window_start
    except ValueError:
        raise http_error(status_code=400, detail="Invalid cursor")


def encode_ranked_cursor(
    score: int,
    created_at: datetime,
    item_id: int,
    window_start: datetime,
) -> str:
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=UTC)
    if window_start.tzinfo is None:
        window_start = window_start.replace(tzinfo=UTC)
    value = f"{score}|{created_at.isoformat()}|{item_id}|{window_start.isoformat()}"
    return base64.urlsafe_b64encode(value.encode()).decode()
