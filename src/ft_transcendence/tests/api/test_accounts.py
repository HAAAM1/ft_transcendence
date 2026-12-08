from fastapi.testclient import TestClient
from fastapi import status
import httpx2

from ft_transcendence.models.account import AccountRead, Account
from ft_transcendence.database import USER_ROLE_NAME
from ft_transcendence.models.session import AuthSession
from ft_transcendence.utils.utils import time_now

from ft_transcendence.dependencies import SessionDep
from sqlalchemy import select
from ft_transcendence.utils.security import verify_password


def test_auth_status(client: TestClient):
    response: httpx2.Response = client.get("/auth/status")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    data = response.json()
    assert "detail" in data


def test_create_accounts_post(client: TestClient, db_session):
    response: httpx2.Response = client.post(
        "/accounts",
        json={
            "display_name": "str ing",
            "email": "    user@example.com   ",
            "password": "stringstring",
        },
    )

    assert response.status_code == status.HTTP_201_CREATED

    data = AccountRead.model_validate(response.json())

    assert data.id is not None
    assert data.email == "user@example.com"
    assert data.profile.account_id == data.id
    assert data.profile.display_name == "str ing"
    assert data.profile.avatar_url
    assert data.role is not None
    assert data.role.name == USER_ROLE_NAME

    (account,) = db_session.exec(
        select(Account).where(Account.email == "user@example.com")
    ).one()

    assert account.id == data.id
    assert account.email == data.email

    assert account.password_hash != "stringstring"
    assert verify_password("stringstring", account.password_hash)

    assert account.profile is not None
    assert account.profile.account_id == account.id
    assert account.profile.display_name == "str ing"
    assert account.profile.avatar_url

    assert account.role is not None
    assert account.role.name == USER_ROLE_NAME


import pytest
from fastapi import status


@pytest.mark.parametrize(
    "payload",
    [
        pytest.param(
            {
                "display_name": "User",
                "email": "invalid-email",
                "password": "stringstring",
            },
            id="invalid-email",
        ),
        pytest.param(
            {
                "display_name": "User",
                "password": "stringstring",
            },
            id="missing-email",
        ),
        pytest.param(
            {
                "display_name": "User",
                "email": "user@example.com",
            },
            id="missing-password",
        ),
    ],
)
def test_create_accounts_post_invalid_input(client, payload):
    response = client.post("/accounts", json=payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    errors = response.json()["detail"]
    assert errors


def test_create_accounts_duplicate_email(client):
    client.post(
        "/accounts",
        json={
            "display_name": "str ing",
            "email": "    user@example.com   ",
            "password": "stringstring",
        },
    )
    response: httpx2.Response = client.post(
        "/accounts",
        json={
            "display_name": "str ing",
            "email": "    user@example.com   ",
            "password": "stringstring",
        },
    )
    assert response.status_code == status.HTTP_409_CONFLICT
    assert response.json()["detail"] == "Email already registered"
