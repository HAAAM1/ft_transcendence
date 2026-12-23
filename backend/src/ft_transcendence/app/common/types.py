from typing import Annotated, Any

from pydantic import BeforeValidator


def _validate_and_strip_str(value: Any) -> Any:
    """Reject null bytes (which crash PostgreSQL text queries with 500) and trim whitespace."""
    if isinstance(value, str):
        if "\x00" in value:
            raise ValueError("Text cannot contain null characters")
        return value.strip()
    return value


TrimmedStr = Annotated[str, BeforeValidator(_validate_and_strip_str)]
