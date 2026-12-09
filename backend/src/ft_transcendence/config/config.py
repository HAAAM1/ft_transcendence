from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    db_drivername: str = "postgresql+psycopg"
    session_cookie_name: str = "session_id"
    db_name: str
    db_user: str
    db_password: str
    db_port: int
    db_host: str
    auth_session_expire_minutes: int = 1440
    pr_avatar_default_url: str
    PR_MINIMUM_AGE: int
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env.example", env_file_encoding="utf-8"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
