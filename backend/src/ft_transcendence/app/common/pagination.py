import base64
from datetime import datetime

from ft_transcendence.app.core.exceptions import http_error


def decode_cursor(cursor: str) -> tuple[datetime, int]:
    try:
        decoded = base64.b64decode(
            cursor,
            altchars=b"-_",
            validate=True,
        ).decode()

        created_at_str, account_id_str = decoded.split("|")

        cursor_created_at = datetime.fromisoformat(created_at_str)
        if cursor_created_at.tzinfo is None:
            raise ValueError

        account_id = int(account_id_str)

        return cursor_created_at, account_id
    except ValueError:
        raise http_error(status_code=400, detail="Invalid cursor")


def encode_cursor(created_at: datetime, account_id: int) -> str:
    value = f"{created_at.isoformat()}|{account_id}"

    encoded = base64.urlsafe_b64encode(value.encode()).decode()

    return encoded


def decode_ranked_cursor(cursor: str) -> tuple[int, datetime, int, datetime]:
    try:
        decoded = base64.b64decode(
            cursor,
            altchars=b"-_",
            validate=True,
        ).decode()
        score_str, created_at_str, post_id_str, window_start_str = decoded.split("|")
        score = int(score_str)
        created_at = datetime.fromisoformat(created_at_str)
        post_id = int(post_id_str)
        window_start = datetime.fromisoformat(window_start_str)
        if score < 0 or created_at.tzinfo is None or window_start.tzinfo is None:
            raise ValueError
        return score, created_at, post_id, window_start
    except ValueError:
        raise http_error(status_code=400, detail="Invalid cursor")


def encode_ranked_cursor(
    score: int,
    created_at: datetime,
    post_id: int,
    window_start: datetime,
) -> str:
    value = f"{score}|{created_at.isoformat()}|{post_id}|{window_start.isoformat()}"
    return base64.urlsafe_b64encode(value.encode()).decode()

