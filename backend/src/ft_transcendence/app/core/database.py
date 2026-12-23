from collections.abc import Generator
from contextlib import contextmanager

from sqlalchemy import URL
from sqlmodel import Session, SQLModel, create_engine

from ft_transcendence.app.core.config import get_settings
from ft_transcendence.app.core.bootstrap import (
    ADMIN_PERMISSIONS,
    ADMIN_ROLE_NAME,
    REQUIRED_PERMISSIONS,
    USER_PERMISSIONS,
    USER_ROLE_NAME,
    bootstrap_authorization,
)

url = URL.create(
    drivername=get_settings().db_drivername,
    username=get_settings().db_user,
    password=get_settings().db_password,
    host=get_settings().db_host,
    database=get_settings().db_name,
    port=get_settings().db_port,
)
engine = create_engine(url, echo=True)


def create_tables():
    from ft_transcendence.app.features import registry  # noqa: F401
    from ft_transcendence.app.features.uploads.model import QUEUE_DELETED_AUDIO

    SQLModel.metadata.create_all(engine)
    if engine.dialect.name == "postgresql":
        with engine.begin() as connection:
            for statement in QUEUE_DELETED_AUDIO:
                connection.exec_driver_sql(statement)


@contextmanager
def get_session() -> Generator[Session]:
    with Session(engine) as session:
        yield session


if __name__ == "__main__":
    print("creating tables ....")
    create_tables()
