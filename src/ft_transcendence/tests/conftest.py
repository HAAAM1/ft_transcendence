from sqlmodel import create_engine
from fastapi.testclient import TestClient
from sqlalchemy import event

sqli_engine = create_engine("sqlite:///test.db")

from unittest.mock import patch

engine_patcher = patch("ft_transcendence.database.database.engine", sqli_engine)
engine_patcher.start()
import ft_transcendence.models
from ft_transcendence.main import app

@event.listens_for(sqli_engine, "connect")
def register_sqlite_functions(dbapi_connection, connection_record):
    dbapi_connection.create_function("least", 2, min, deterministic=True)
    dbapi_connection.create_function("greatest", 2, max, deterministic=True)

def test_foo():
    with TestClient(app) as testClient:
        print("passed")
test_foo()