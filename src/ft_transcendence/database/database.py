from contextlib import contextmanager
from sqlmodel import Session
from sqlmodel import SQLModel, create_engine
from sqlalchemy import URL
from ft_transcendence.config import get_settings 
from collections.abc import Generator

url = URL.create(
    drivername=get_settings().db_drivername,
    username=get_settings().db_user,
    password=get_settings().db_password,
    host=get_settings().db_host,
    database=get_settings().db_name
)
engine = create_engine(url, echo=True)


def create_tables():
    import ft_transcendence.models
    SQLModel.metadata.create_all(engine)

@contextmanager
def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session

def get_db() -> Generator[Session, None, None]:
    with Session(engine) as session:
          yield session

if __name__ == "__main__":
    print("creating tables ....")
    create_tables()
