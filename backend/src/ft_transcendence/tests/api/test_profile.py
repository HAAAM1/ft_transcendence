from fastapi import status
import pytest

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
