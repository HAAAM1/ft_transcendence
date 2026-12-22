from fastapi import status
from fastapi.testclient import TestClient
from sqlalchemy import inspect
from sqlmodel import Session

from ft_transcendence.tests.conftest import xnashPassword


def test_no_society_messages_table(client: TestClient, db_session: Session):
    table_names = set(inspect(db_session.get_bind()).get_table_names())
    assert "societies" in table_names
    assert "society_members" in table_names
    assert "society_messages" not in table_names


def test_organization_lifecycle_members_and_posts(
    client: TestClient,
    create_account,
    sign_as_xnash,
):
    _, owner = sign_as_xnash
    member_acc = create_account("member1", "member1@1337.ma", xnashPassword)
    member_id = member_acc["id"]

    # 1. Create organization
    create_res = client.post(
        "/societies",
        json={"name": "42 Builders", "description": "Initial desc", "is_public": True},
    )
    assert create_res.status_code == status.HTTP_201_CREATED, create_res.text
    society_id = create_res.json()["id"]
    assert create_res.json()["owner_id"] == owner["id"]
    assert create_res.json()["member_count"] == 1

    # 2. View and edit organization
    list_res = client.get("/societies", params={"q": "Builders"})
    assert list_res.status_code == status.HTTP_200_OK
    assert [s["id"] for s in list_res.json()["societies"]] == [society_id]

    my_res = client.get("/societies/me")
    assert my_res.status_code == status.HTTP_200_OK
    assert [s["id"] for s in my_res.json()["societies"]] == [society_id]

    edit_res = client.patch(
        f"/societies/{society_id}",
        json={"name": "42 Builders Updated", "description": "Updated desc"},
    )
    assert edit_res.status_code == status.HTTP_200_OK, edit_res.text
    assert edit_res.json()["name"] == "42 Builders Updated"
    assert edit_res.json()["description"] == "Updated desc"

    # 3. Add user to organization
    add_res = client.post(
        f"/societies/{society_id}/members",
        json={"account_id": member_id, "role": "member"},
    )
    assert add_res.status_code == status.HTTP_201_CREATED, add_res.text
    assert add_res.json()["member"]["account_id"] == member_id

    members_res = client.get(f"/societies/{society_id}/members")
    assert members_res.status_code == status.HTTP_200_OK
    assert {m["member"]["account_id"] for m in members_res.json()["members"]} == {
        owner["id"],
        member_id,
    }

    # 4. Log in as added member and create/read a post inside organization (immutable after publish)
    login_member = client.post(
        "/sessions",
        json={"email": "member1@1337.ma", "password": xnashPassword},
    )
    assert login_member.status_code == status.HTTP_201_CREATED

    post_create = client.post(
        f"/societies/{society_id}/posts",
        data={"content": "Org announcement"},
    )
    assert post_create.status_code == status.HTTP_201_CREATED, post_create.text
    post_id = post_create.json()["id"]
    assert post_create.json()["society_id"] == society_id
    assert post_create.json()["society_name"] == "42 Builders Updated"

    post_read = client.get(f"/societies/{society_id}/posts")
    assert post_read.status_code == status.HTTP_200_OK
    assert [p["id"] for p in post_read.json()["posts"]] == [post_id]
    assert post_read.json()["posts"][0]["society_name"] == "42 Builders Updated"

    post_patch = client.patch(
        f"/societies/{society_id}/posts/{post_id}",
        json={"content": "Org announcement edited"},
    )
    assert post_patch.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    api_post_put = client.put(
        f"/api/v1/societies/{society_id}/posts/{post_id}",
        json={"content": "Org announcement edited"},
    )
    assert api_post_put.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    # 5. Switch back to owner, remove user, delete post, and delete organization
    login_owner = client.post(
        "/sessions",
        json={"email": owner["email"], "password": xnashPassword},
    )
    assert login_owner.status_code == status.HTTP_201_CREATED

    remove_res = client.delete(f"/societies/{society_id}/members/{member_id}")
    assert remove_res.status_code == status.HTTP_204_NO_CONTENT

    members_after = client.get(f"/societies/{society_id}/members")
    assert members_after.status_code == status.HTTP_200_OK
    assert [m["member"]["account_id"] for m in members_after.json()["members"]] == [owner["id"]]

    del_post_res = client.delete(f"/societies/{society_id}/posts/{post_id}")
    assert del_post_res.status_code == status.HTTP_204_NO_CONTENT

    del_soc_res = client.delete(f"/societies/{society_id}")
    assert del_soc_res.status_code == status.HTTP_204_NO_CONTENT
    assert client.get(f"/societies/{society_id}").status_code == status.HTTP_404_NOT_FOUND


def test_private_society_hidden_from_listing_and_bookmarks_after_removal(
    client: TestClient,
    create_account,
    sign_as_xnash,
):
    _, owner = sign_as_xnash
    member_acc = create_account("priv_member", "priv@1337.ma", xnashPassword)
    member_id = member_acc["id"]

    soc_res = client.post(
        "/societies",
        json={"name": "Hidden Org", "description": "Secret", "is_public": False},
    )
    assert soc_res.status_code == status.HTTP_201_CREATED
    society_id = soc_res.json()["id"]

    assert (
        client.post(
            f"/societies/{society_id}/members",
            json={"account_id": member_id, "role": "member"},
        ).status_code
        == status.HTTP_201_CREATED
    )

    post_res = client.post(
        f"/societies/{society_id}/posts",
        data={"content": "Internal only"},
    )
    assert post_res.status_code == status.HTTP_201_CREATED
    post_id = post_res.json()["id"]

    # Member logs in, sees the private society, likes and bookmarks the post
    assert (
        client.post(
            "/sessions",
            json={"email": "priv@1337.ma", "password": xnashPassword},
        ).status_code
        == status.HTTP_201_CREATED
    )
    assert [s["id"] for s in client.get("/societies").json()["societies"]] == [society_id]
    assert client.post(f"/posts/{post_id}/likes").status_code == status.HTTP_201_CREATED
    assert client.post(f"/posts/{post_id}/bookmarks").status_code == status.HTTP_201_CREATED
    assert [p["id"] for p in client.get("/bookmarks").json()["posts"]] == [post_id]

    # Owner removes member -> private society, bookmarks, and liked posts are hidden
    assert (
        client.post(
            "/sessions",
            json={"email": owner["email"], "password": xnashPassword},
        ).status_code
        == status.HTTP_201_CREATED
    )
    assert (
        client.delete(f"/societies/{society_id}/members/{member_id}").status_code
        == status.HTTP_204_NO_CONTENT
    )

    assert (
        client.post(
            "/sessions",
            json={"email": "priv@1337.ma", "password": xnashPassword},
        ).status_code
        == status.HTTP_201_CREATED
    )
    assert client.get("/societies").json()["societies"] == []
    assert client.get("/bookmarks").json()["posts"] == []
    assert client.get(f"/accounts/{member_id}/posts/liked").json()["posts"] == []
    assert client.delete(f"/societies/{society_id}/posts/{post_id}").status_code == status.HTTP_403_FORBIDDEN


def test_post_pagination_with_identical_timestamps(
    client: TestClient,
    sign_as_xnash,
    db_session: Session,
):
    from ft_transcendence.app.common.utils import time_now
    from ft_transcendence.app.features.posts.model import Post

    _, account = sign_as_xnash
    same_time = time_now()
    posts = [
        Post(account_id=account["id"], content=f"Post {i}", created_at=same_time)
        for i in range(3)
    ]
    db_session.add_all(posts)
    db_session.commit()
    for p in posts:
        db_session.refresh(p)

    page1 = client.get(f"/accounts/{account['id']}/posts", params={"limit": 2})
    assert page1.status_code == status.HTTP_200_OK, page1.text
    p1 = page1.json()
    assert [item["id"] for item in p1["posts"]] == [posts[2].id, posts[1].id]
    assert p1["cursor"] is not None

    page2 = client.get(
        f"/accounts/{account['id']}/posts",
        params={"limit": 2, "cursor": p1["cursor"]},
    )
    assert page2.status_code == status.HTTP_200_OK, page2.text
    p2 = page2.json()
    assert [item["id"] for item in p2["posts"]] == [posts[0].id]
    assert p2["cursor"] is None
