from io import BytesIO

import pytest
from fastapi import status
from PIL import Image


def assert_profile(client, account_id, expected):

    r = client.get(f"/accounts/{account_id}/profiles") 
    assert r.status_code  == 200
    assert r.json() == expected
    expected_keys = {"account_id", "display_name", "bio", "avatar_url"}
    assert set(r.json().keys()) == expected_keys

def test_get_my_profile(client, sign_as_xnash):
    r = client.get(f"/accounts/{sign_as_xnash[1]['id']}/profiles/")
    assert r.status_code == status.HTTP_200_OK
    data = r.json()


def test_someone_profile(client, sign_as_xnash, create_account):
    account = create_account("User", "mnasih@xxxx.com", "123456789poiu")
    r = client.get(f"/accounts/{account['id']}/profiles/")
    assert r.json() == account["profile"]


def patch_account_profile(client, account_id: int, payload: dict):
    return client.patch(f"/accounts/{account_id}/profiles/", json=payload)




@pytest.mark.parametrize(
    ("field", "inputf"),
    [
        ("display_name", "xnash"),
        ("display_name", 50 * "1"),
        ("bio", 149 * "1"),
        
    ]
)
def test_update_profile(client, sign_as_xnash, field, inputf):
    _, xnash = sign_as_xnash
    r = patch_account_profile(client, xnash['id'], {field: inputf}
    )
    expected = {**xnash["profile"], field:inputf}
    assert_profile(client, xnash["id"], expected)

def test_clear_bio(client, sign_as_xnash):
    _, xnash = sign_as_xnash
    r = patch_account_profile(client, xnash['id'], {"display_name": "dis", "bio" : "bio"}
    )
    expected = {**xnash["profile"], "display_name": "dis", "bio" : "bio"}
    assert_profile(client, xnash["id"], expected)
    r = patch_account_profile(client, xnash['id'], {"bio" : None})
    expected = {**expected, "bio" : None} 
    assert_profile(client, xnash["id"], expected)

@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("display_name", "      "),
        ("display_name", None),
        ("bio", "             "),
        ("bio", ""),
        ("display_name", "x" * 51),
        ("bio", "x" * 151),
    ]
)
def test_invalid_values(client, sign_as_xnash, create_account, field, value):
    _, xnash = sign_as_xnash
    r = patch_account_profile(client, xnash["id"], {field : value})
    assert r.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    

def valid_patch(client, account_id: int, payload: dict):
    r = client.patch(f"/accounts/{account_id}/profiles/", json=payload)
    assert r.status_code == status.HTTP_200_OK
    return r.json()
    
@pytest.mark.parametrize(
    ("field, input, expected"),
    [
        ("bio", "         bio          ", "bio"),
        ("bio", "bio          ", "bio"),
        ("bio", "               bio     ", "bio"),
        ("display_name", "               bio     ", "bio"),
        ("display_name", "           bio     ", "bio"),
        ("display_name", "       " * 10 + "1" * 50 + " ", "1" * 50)
    ]
)
def test_trimming(client, sign_as_xnash, field, input, expected):
    _, xnash = sign_as_xnash
    pxnash = xnash["profile"]
    profile = {**pxnash, field:expected}
    assert profile == valid_patch(client, pxnash["account_id"], {field: input})

def test_get_missing_profile(client, sign_as_xnash):
    r = client.get("/accounts/-1/profiles")
    assert r.status_code == status.HTTP_404_NOT_FOUND
    
def test_update_missing_profile(client, sign_as_xnash):
    _, xnash = sign_as_xnash
    r = client.patch(f"/accounts/-1/profiles", json={"display_name":"whatever"})
    assert r.status_code == status.HTTP_403_FORBIDDEN


def test_search_profiles_cursor_pagination(client, create_account, sign_as_xnash):
    matching_ids = {
        create_account(f"Player {i}", f"player{i}@example.com", "stringstring")["id"]
        for i in range(3)
    }
    create_account("Spectator", "spectator@example.com", "stringstring")
    params = {"q": "Player", "limit": 2}

    response = client.get("/profiles", params=params)
    print(response.json())
    assert response.status_code == status.HTTP_200_OK
    first_page = response.json()
    first_ids = [profile["account_id"] for profile in first_page["profiles"]]
    assert len(first_ids) == 2
    assert first_page["cursor"]

    response = client.get("/profiles", params={**params, "cursor": first_page["cursor"]})
    assert response.status_code == status.HTTP_200_OK
    last_page = response.json()
    last_ids = [profile["account_id"] for profile in last_page["profiles"]]
    assert len(last_ids) == 1
    assert set(first_ids + last_ids) == matching_ids
    assert last_page["cursor"] is None


def test_upload_and_replace_avatar(client, sign_as_xnash, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    _, account = sign_as_xnash
    url = f"/accounts/{account['id']}/profiles/avatar"
    assert client.get(url).status_code == 404

    for color in ((255, 0, 0), (0, 0, 255)):
        image = BytesIO()
        Image.new("RGB", (16, 16), color).save(image, "PNG")
        response = client.put(
            url, files={"avatar": ("avatar.png", image.getvalue(), "image/png")}
        )
        assert response.status_code == 200
        assert response.json()["avatar_url"] == url

        avatar = client.get(url)
        assert avatar.status_code == 200
        assert avatar.headers["content-type"] == "image/png"
        with Image.open(BytesIO(avatar.content)) as saved:
            assert saved.convert("RGB").getpixel((0, 0)) == color
