from collections.abc import Generator
from contextlib import contextmanager

from sqlalchemy import URL
from sqlmodel import Session, SQLModel, create_engine

from ft_transcendence.config import get_settings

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
    SQLModel.metadata.create_all(engine)


@contextmanager
def get_session() -> Generator[Session]:
    with Session(engine) as session:
        yield session


def get_db() -> Generator[Session]:
    with Session(engine) as session:
        yield session


if __name__ == "__main__":
    print("creating tables ....")
    create_tables()
