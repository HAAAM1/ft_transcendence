from typing import Annotated, Any

from pydantic import BeforeValidator


def _strip_str(value: Any) -> Any:
    if isinstance(value, str):
        return value.strip()
    return value


TrimmedStr = Annotated[str, BeforeValidator(_strip_str)]
