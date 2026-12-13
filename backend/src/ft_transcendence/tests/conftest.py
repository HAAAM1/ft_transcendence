from datetime import datetime, timedelta, timezone
from unittest.mock import patch
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel, Session

# Replace these imports with your actual app modules
from ft_transcendence.main import app
from ft_transcendence.database import database as db_module
from ft_transcendence.database.database import get_session

from ft_transcendence.dependencies import get_db
from ft_transcendence.models.account import AccountCreate
# Optional: import any module that executed `from ft_transcendence.database.database import engine`
# from ft_transcendence.routers import auth as auth_router

TEST_DB_NAME = "ft_transcendence_test"


def ensure_test_database() -> None:
    """Connect to the `postgres` admin database in AUTOCOMMIT mode and create `db_name` if missing."""
    settings = db_module.get_settings()
    admin_url = URL.create(
        drivername=settings.db_drivername,
        username=settings.db_user,
        password=settings.db_password,
        host=settings.db_host,
        database="postgres",
    )

    admin_engine = create_engine(admin_url, isolation_level="AUTOCOMMIT", echo=False)
    try:
        with admin_engine.connect() as conn:
            exists = conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :dbname"),
                {"dbname": TEST_DB_NAME},
            ).scalar()

            if not exists:
                conn.execute(text(f'CREATE DATABASE "{TEST_DB_NAME}"'))
    finally:
        admin_engine.dispose()


def build_test_postgres_engine(db_name: str = TEST_DB_NAME):
    settings = db_module.get_settings()
    test_url = URL.create(
        drivername=settings.db_drivername,
        username=settings.db_user,
        password=settings.db_password,
        host=settings.db_host,
        database=db_name,
    )
    return create_engine(test_url, echo=False)


@pytest.fixture(scope="session")
def pg_test_engine():

    ensure_test_database()
    engine = build_test_postgres_engine()

    SQLModel.metadata.drop_all(engine)
    try:
        yield engine
    finally:
        SQLModel.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture(scope="session")
def patched_engine(pg_test_engine):

    engine_patcher = patch(
        "ft_transcendence.database.database.engine",
        pg_test_engine,
    )
    engine_patcher.start()
    try:
        yield pg_test_engine
    finally:
        engine_patcher.stop()


@pytest.fixture
def db_session(patched_engine):
    connection = patched_engine.connect()
    transaction = connection.begin()

    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
        expire_on_commit=False,
    )

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session):
    def _override_get_session():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

xnashPassword = "012345678912"

@pytest.fixture(scope="function")
def create_xnash(client):
    r = client.post(
        "/accounts",
        json={
            "display_name": "xnash11",
            "email": "xnash@1337.ma",
            "password": xnashPassword,
        },
    )
    assert r.status_code == 201, r.json()
    return r.json()
   

@pytest.fixture()
def create_account(client):
    def create(display_name:str, email:str, password:str) -> AccountCreate:
        r = client.post(
			"/accounts",
			json={
				"display_name": display_name,
				"email": email,
				"password": password
			},
		)
        assert r.status_code == 201, r.json()
        return r.json()
    return create

@pytest.fixture()
def _create_and_login_fc():
    def create_and_login(display_name:str, email:str, password:str) -> AccountCreate:
        r = client.post("/accounts",
                json={
                    "display_name": display_name,
                    "email": email,
                    "password": password
                },
            )
        assert r.status_code == 201, r.json()
        r1 = client.post("/sessions",
                        json={
                            "email": email,
                            "password": password
                        },
                    )
        assert r1.status_code == 201, r.json()
        return r.json(), r1.json()
    return create_and_login

@pytest.fixture(scope="function")
def sign_as_xnash(client, create_xnash):
    r = client.post("/sessions", 
          json={
          "email": create_xnash["email"],
          "password": "012345678912"})
    assert r.status_code == 201, r.json()
    return r.json(), create_xnash

@pytest.fixture(scope="function")
def fc_sign_as_xnash(client, create_xnash):
    def sign():
        r = client.post("/sessions", 
            json={
            "email": create_xnash["email"],
            "password": "012345678912"})
        return r
    return sign
