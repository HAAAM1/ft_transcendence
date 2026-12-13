from fastapi.testclient import TestClient
import httpx2
from fastapi import status
from ft_transcendence.database.bootstrap import USER_ROLE_NAME

# def test_auth_status_not_authorized(client: TestClient):
#     response: httpx2.Response = client.get("/auth/status")
#     assert response.status_code == status.HTTP_401_UNAUTHORIZED
#     data = response.json()
#     assert "detail" in data

# def test_auth_status_authorized(client: TestClient, sign_as_xnash):
#     response: httpx2.Response = client.get("/auth/status")
#     assert response.status_code == status.HTTP_200_OK
#     data = response.json()
#     assert data["role"] == USER_ROLE_NAME
#     print(data)