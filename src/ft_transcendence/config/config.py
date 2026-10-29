from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict



class Settings(BaseSettings):
    db_drivername:str="postgresql+psycopg"
    db_name:str
    db_user:str
    db_password:str
    db_port:int
    db_host:str
    pr_avatar_default_url:str
    PR_MINIMUM_AGE:int
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
