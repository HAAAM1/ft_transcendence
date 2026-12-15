from unittest.mock import patch

from fastapi import status
from sqlmodel import select

from ft_transcendence.config import get_settings
from ft_transcendence.models.session_location import SessionLocation
from ft_transcendence.tests.conftest import xnashPassword
import httpx2

def test_valid_login(client, create_xnash):
    response = client.post(
        "/sessions",
        json={"email": create_xnash["email"], "password": xnashPassword},
    )

    assert response.status_code == status.HTTP_201_CREATED, response.text
    # assert response.json()["account_id"] == create_xnash["id"]
    cookie_name = get_settings().session_cookie_name
    assert response.cookies.get(cookie_name), f"Missing or empty {cookie_name} cookie"

def test_wrong_password(client, create_xnash):
    response = client.post(
        "/sessions",
        json={"email": create_xnash["email"], "password": "wrongpassword"},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    data = response.json()
    assert "detail" in data
    assert data["detail"] == "Invalid email or password"


def test_current_session(client, create_xnash):
    response = client.post(
        "/sessions",
        json={"email": create_xnash["email"], "password": xnashPassword},
    )
    assert response.status_code == status.HTTP_201_CREATED
    response1 = client.get("/sessions/current")
    assert response.json() == response1.json(), "different json"


def test_delete_session(client, create_xnash):
    response = client.post(
        "/sessions",
        json={"email": create_xnash["email"], "password": xnashPassword},
    )
    assert response.status_code == status.HTTP_201_CREATED
    response1 = client.delete("/sessions/current")
    assert response1.status_code == status.HTTP_204_NO_CONTENT
    response1 = client.get("/sessions/current")
    assert response1.status_code == status.HTTP_401_UNAUTHORIZED, (
        "session wasnt deleted"
    )


def test_delete_session1(client, create_xnash):
    response : httpx2.response = client.post(
        "/sessions",
        json={"email": create_xnash["email"], "password": xnashPassword},
    )
    assert response.status_code == status.HTTP_201_CREATED
    cookie_name = get_settings().session_cookie_name
    assert cookie_name in response.cookies
    cookie_value = client.cookies[get_settings().session_cookie_name]
    print(cookie_value)
    response1 = client.delete("/sessions/current")
    assert response1.status_code == status.HTTP_204_NO_CONTENT
    assert cookie_name not in response1.cookies
    response1 = client.get("/sessions/current", 
            headers={"Cookie" : f"{cookie_name}={cookie_value}"})
    assert response1.status_code == status.HTTP_401_UNAUTHORIZED, (
        "session wasnt deleted"
    )

def test_get_sessions(client, fc_sign_as_xnash):
    i = 17
    clients = {}
    while (i):
       clients[i] = fc_sign_as_xnash()
       i = i - 1
    i = 17
    while (i):
        assert clients[i].status_code == status.HTTP_201_CREATED
        i = i - 1
    response = client.get("/sessions")
    data = response.json()
    print(data)
    assert len(data["sessions"]) == 17

def test_get_sessions_with_pagination(client, fc_sign_as_xnash):
    i = 17
    clients = {}
    while (i):
       clients[i] = fc_sign_as_xnash()
       i = i - 1
    i = 17
    
    response = client.get("/sessions", params={"limit" : 5})
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "sessions" in data
    assert "next_cursor" in data
    print(data)
    assert len(data["sessions"]) == 5
    response = client.get("/sessions", params={"limit" : 99, "next_cursor" : data["next_cursor"]})

def test_get_session_with_pagination2(client, fc_sign_as_xnash):
    i = 13
    clients = {}
    while (i):
        clients[i] = fc_sign_as_xnash()
        i = i - 1
    cursor : str | None = None
    while (1):
        params = {"limit" : 1}
        if cursor:
            params["cursor"] = cursor
        response = client.get("/sessions", params=params)
        data = response.json()
        i = i + 1
        cursor = data["next_cursor"]
        print(cursor)
        if (not cursor):
            break
    assert i == 13


def test_delete_other_session_keeps_current_session(client, fc_sign_as_xnash):
    other_login = fc_sign_as_xnash()
    assert other_login.status_code == status.HTTP_201_CREATED, other_login.text
    other_session_id = other_login.json()["id"]

    current_login = fc_sign_as_xnash()
    assert current_login.status_code == status.HTTP_201_CREATED, current_login.text
    current_session_id = current_login.json()["id"]
    assert current_session_id != other_session_id

    deleted = client.delete(f"/sessions/{other_session_id}")
    assert deleted.status_code == status.HTTP_204_NO_CONTENT, deleted.text

    current = client.get("/sessions/current")
    assert current.status_code == status.HTTP_200_OK, current.text
    assert current.json()["id"] == current_session_id

    sessions = client.get("/sessions")
    assert sessions.status_code == status.HTTP_200_OK, sessions.text
    assert [session["id"] for session in sessions.json()["sessions"]] == [
        current_session_id
    ]


def test_delete_session_belonging_to_another_account(client, fc_sign_as_xnash):
    other_email = "other-session-owner@example.com"
    signup = client.post(
        "/accounts",
        json={
            "display_name": "other_owner",
            "email": other_email,
            "password": xnashPassword,
        },
    )
    assert signup.status_code == status.HTTP_201_CREATED, signup.text

    other_login = client.post(
        "/sessions", json={"email": other_email, "password": xnashPassword}
    )
    assert other_login.status_code == status.HTTP_201_CREATED, other_login.text
    other_session_id = other_login.json()["id"]
    cookie_name = get_settings().session_cookie_name
    other_token = client.cookies[cookie_name]

    current_login = fc_sign_as_xnash()
    assert current_login.status_code == status.HTTP_201_CREATED, current_login.text

    deleted = client.delete(f"/sessions/{other_session_id}")
    assert deleted.status_code == status.HTTP_404_NOT_FOUND, deleted.text

    current = client.get(
        "/sessions/current", headers={"Cookie": f"{cookie_name}={other_token}"}
    )
    assert current.status_code == status.HTTP_200_OK, current.text
    assert current.json()["id"] == other_session_id
        
        
    
    
    
   
