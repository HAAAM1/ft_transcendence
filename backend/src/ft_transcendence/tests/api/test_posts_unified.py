from io import BytesIO

from fastapi import status
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import inspect
from sqlmodel import Session, select

from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor
from ft_transcendence.app.features.api_keys.service import MAX_API_KEYS_PER_ACCOUNT
from ft_transcendence.app.features.bookmarks.model import Bookmark
from ft_transcendence.app.features.likes.model import PostLike
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.public_api.description import PUBLIC_API_TITLE
from ft_transcendence.app.features.societies.model import Society, SocietyMember
from ft_transcendence.tests.conftest import xnashPassword


def _make_png_bytes() -> bytes:
    buf = BytesIO()
    Image.new("RGB", (8, 8), color=(10, 120, 200)).save(buf, format="PNG")
    return buf.getvalue()


def test_only_posts_table_exists_without_comments_or_replies(client: TestClient, db_session: Session):
    table_names = set(inspect(db_session.get_bind()).get_table_names())
    assert "posts" in table_names
    assert "comments" not in table_names
    assert "replies" not in table_names


def test_unified_posts_nested_comments_likes_bookmarks_and_cascade(
    client: TestClient,
    sign_as_xnash,
    db_session: Session,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    _, account = sign_as_xnash
    account_id = account["id"]

    # 1. Create a top-level post with an image attachment
    post_res = client.post(
        f"/accounts/{account_id}/posts",
        data={"content": "Top level post"},
        files={"file": ("post.png", _make_png_bytes(), "image/png")},
    )
    assert post_res.status_code == status.HTTP_201_CREATED, post_res.text
    post_data = post_res.json()
    post_id = post_data["id"]
    assert post_data["parent_id"] is None
    assert post_data["society_id"] is None
    assert post_data["society_name"] is None
    assert post_data["comment_count"] == 0
    assert post_data["attachment_url"] == f"/posts/{post_id}/attachement"
    att_res = client.get(post_data["attachment_url"])
    assert att_res.status_code == status.HTTP_200_OK
    assert att_res.headers["content-type"] == "image/png"

    # 2. Create a comment on the post via /posts/{post_id}/comments
    comment_res = client.post(
        f"/posts/{post_id}/comments",
        data={"content": "First comment"},
    )
    assert comment_res.status_code == status.HTTP_201_CREATED, comment_res.text
    comment_data = comment_res.json()
    comment_id = comment_data["id"]
    assert comment_data["parent_id"] == post_id
    assert comment_data["like_count"] == 0
    assert comment_data["comment_count"] == 0
    assert comment_data["liked_by_me"] is False
    assert comment_data["bookmarked_by_me"] is False

    # 3. Create a nested comment (reply) on the comment via /posts/{comment_id}/comments
    nested_res = client.post(
        f"/posts/{comment_id}/comments",
        data={"content": "Nested comment"},
    )
    assert nested_res.status_code == status.HTTP_201_CREATED, nested_res.text
    nested_data = nested_res.json()
    nested_id = nested_data["id"]
    assert nested_data["parent_id"] == comment_id

    # 4. Create a deeper nested comment via /posts/{nested_id}/comments
    deep_res = client.post(
        f"/posts/{nested_id}/comments",
        data={"content": "Deep nested comment"},
    )
    assert deep_res.status_code == status.HTTP_201_CREATED, deep_res.text
    deep_data = deep_res.json()
    assert deep_data["parent_id"] == nested_id

    # 5. Like and bookmark both comments using the posts endpoints
    for target_id in (comment_id, nested_id):
        like_res = client.post(f"/posts/{target_id}/likes")
        assert like_res.status_code == status.HTTP_201_CREATED, like_res.text
        assert like_res.json() == {"post_id": target_id, "like_count": 1}

        bookmark_res = client.post(f"/posts/{target_id}/bookmarks")
        assert bookmark_res.status_code == status.HTTP_201_CREATED, bookmark_res.text
        assert bookmark_res.json() == {"post_id": target_id, "bookmarked": True}

    # 6. Verify GET /posts/{id} returns hydrated comment & nested comment
    fetched_comment = client.get(f"/posts/{comment_id}")
    assert fetched_comment.status_code == status.HTTP_200_OK
    assert fetched_comment.json()["like_count"] == 1
    assert fetched_comment.json()["comment_count"] == 1
    assert fetched_comment.json()["liked_by_me"] is True
    assert fetched_comment.json()["bookmarked_by_me"] is True
    assert fetched_comment.json()["parent_id"] == post_id

    # 7. Verify GET /posts/{id}/comments works at every level
    comments_list = client.get(f"/posts/{post_id}/comments")
    assert comments_list.status_code == status.HTTP_200_OK
    assert [item["id"] for item in comments_list.json()["posts"]] == [comment_id]
    assert comments_list.json()["posts"][0]["liked_by_me"] is True
    assert comments_list.json()["posts"][0]["bookmarked_by_me"] is True
    assert comments_list.json()["posts"][0]["comment_count"] == 1

    single_comment = client.get(f"/posts/{post_id}/comments/{comment_id}")
    assert single_comment.status_code == status.HTTP_200_OK
    assert single_comment.json()["id"] == comment_id

    nested_list = client.get(f"/posts/{comment_id}/comments")
    assert nested_list.status_code == status.HTTP_200_OK
    assert [item["id"] for item in nested_list.json()["posts"]] == [nested_id]
    assert nested_list.json()["posts"][0]["comment_count"] == 1

    deep_list = client.get(f"/posts/{nested_id}/comments")
    assert deep_list.status_code == status.HTTP_200_OK
    assert [item["id"] for item in deep_list.json()["posts"]] == [deep_data["id"]]

    # 8. Verify account posts list, search, and trending only surface top-level posts
    account_posts = client.get(f"/accounts/{account_id}/posts")
    assert account_posts.status_code == status.HTTP_200_OK
    assert [item["id"] for item in account_posts.json()["posts"]] == [post_id]
    assert account_posts.json()["posts"][0]["comment_count"] == 1

    search_res = client.get("/posts", params={"q": "Nested"})
    assert search_res.status_code == status.HTTP_200_OK
    assert search_res.json()["posts"] == []

    search_top = client.get("/posts", params={"q": "Top level"})
    assert search_top.status_code == status.HTTP_200_OK
    assert [item["id"] for item in search_top.json()["posts"]] == [post_id]

    trending_res = client.get("/feed/trending")
    assert trending_res.status_code == status.HTTP_200_OK
    assert [item["id"] for item in trending_res.json()["posts"]] == [post_id]

    # 9. Verify liked and bookmarked lists include liked/bookmarked comments with parent_id
    liked_res = client.get(f"/accounts/{account_id}/posts/liked")
    assert liked_res.status_code == status.HTTP_200_OK
    assert {item["id"] for item in liked_res.json()["posts"]} == {comment_id, nested_id}

    bookmarks_res = client.get("/bookmarks")
    assert bookmarks_res.status_code == status.HTTP_200_OK
    assert {item["id"] for item in bookmarks_res.json()["posts"]} == {comment_id, nested_id}

    # 10. Verify deleting the top-level post cascades to all nested comments, likes, and bookmarks
    delete_res = client.delete(f"/posts/{post_id}")
    assert delete_res.status_code == status.HTTP_204_NO_CONTENT

    db_session.expire_all()
    assert db_session.exec(select(Post)).all() == []
    assert db_session.exec(select(PostLike)).all() == []
    assert db_session.exec(select(Bookmark)).all() == []


def test_private_society_post_comment_isolation(
    client: TestClient,
    create_account,
    sign_as_xnash,
):
    _, _owner = sign_as_xnash
    society_res = client.post(
        "/societies",
        json={"name": "Secret Club", "description": "Private", "is_public": False},
    )
    assert society_res.status_code == status.HTTP_201_CREATED, society_res.text
    society_id = society_res.json()["id"]

    soc_post_res = client.post(
        f"/societies/{society_id}/posts",
        data={"content": "Secret post"},
    )
    assert soc_post_res.status_code == status.HTTP_201_CREATED, soc_post_res.text
    soc_post_id = soc_post_res.json()["id"]

    comment_res = client.post(
        f"/posts/{soc_post_id}/comments",
        data={"content": "Secret comment"},
    )
    assert comment_res.status_code == status.HTTP_201_CREATED, comment_res.text
    comment_data = comment_res.json()
    assert comment_data["society_id"] == society_id
    assert comment_data["society_name"] == "Secret Club"
    assert comment_data["parent_id"] == soc_post_id

    soc_detail = client.get(f"/societies/{society_id}")
    assert soc_detail.status_code == status.HTTP_200_OK
    assert soc_detail.json()["post_count"] == 1

    soc_posts = client.get(f"/societies/{society_id}/posts")
    assert soc_posts.status_code == status.HTTP_200_OK
    assert [p["id"] for p in soc_posts.json()["posts"]] == [soc_post_id]

    outsider_email = "outsider@1337.ma"
    create_account("outsider", outsider_email, xnashPassword)
    login_res = client.post(
        "/sessions",
        json={"email": outsider_email, "password": xnashPassword},
    )
    assert login_res.status_code == status.HTTP_201_CREATED

    comment_id = comment_data["id"]
    assert client.get(f"/posts/{comment_id}").status_code == status.HTTP_403_FORBIDDEN
    assert client.get(f"/posts/{soc_post_id}/comments").status_code == status.HTTP_403_FORBIDDEN
    assert client.post(f"/posts/{comment_id}/likes").status_code == status.HTTP_403_FORBIDDEN
    assert client.post(f"/posts/{comment_id}/bookmarks").status_code == status.HTTP_403_FORBIDDEN
    assert (
        client.post(f"/posts/{soc_post_id}/comments", data={"content": "Intrude"}).status_code
        == status.HTTP_403_FORBIDDEN
    )
    assert client.get("/societies").json()["societies"] == []
    assert client.get(f"/accounts/{_owner['id']}/posts/liked").json()["posts"] == []
    assert client.get("/accounts/999999/posts/liked").status_code == status.HTTP_404_NOT_FOUND


def test_public_api_posts_immutable_after_creation(client: TestClient, sign_as_xnash):
    _session, _account = sign_as_xnash
    key_res = client.post("/api-keys", json={"name": "test-key"})
    assert key_res.status_code == status.HTTP_201_CREATED, key_res.text
    raw_key = key_res.json()["api_key"]
    headers = {"X-API-Key": raw_key}

    create_res = client.post("/api/v1/posts", json={"content": "API post"}, headers=headers)
    assert create_res.status_code == status.HTTP_201_CREATED, create_res.text
    post_id = create_res.json()["id"]

    # Posts cannot be updated after creation
    put_res = client.put(
        f"/api/v1/posts/{post_id}",
        json={"content": "Updated API post"},
        headers=headers,
    )
    assert put_res.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    list_res = client.get("/api/v1/posts", headers=headers)
    assert list_res.status_code == status.HTTP_200_OK
    assert [p["id"] for p in list_res.json()["posts"]] == [post_id]

    del_res = client.delete(f"/api/v1/posts/{post_id}", headers=headers)
    assert del_res.status_code == status.HTTP_204_NO_CONTENT


def test_public_api_dedicated_docs(client: TestClient):
    spec_res = client.get("/api/v1/openapi.json")
    assert spec_res.status_code == status.HTTP_200_OK
    spec = spec_res.json()
    assert spec["info"]["title"] == PUBLIC_API_TITLE
    assert "Secret Societies" in spec["info"]["description"]
    paths = list(spec["paths"].keys())
    assert paths
    assert all(path.startswith("/api/v1/") for path in paths)
    assert "APIKey" in spec["components"]["securitySchemes"]

    docs_res = client.get("/api/v1/docs")
    assert docs_res.status_code == status.HTTP_200_OK
    assert "/api/v1/openapi.json" in docs_res.text

    redoc_res = client.get("/api/v1/redoc")
    assert redoc_res.status_code == status.HTTP_200_OK
    assert "/api/v1/openapi.json" in redoc_res.text


def test_api_key_unique_name_and_delete_by_name(
    client: TestClient,
    create_account,
    sign_as_xnash,
):
    _, owner = sign_as_xnash

    create_res = client.post("/api-keys", json={"name": "  secret-cli  "})
    assert create_res.status_code == status.HTTP_201_CREATED, create_res.text
    assert create_res.json()["name"] == "secret-cli"
    raw_key = create_res.json()["api_key"]

    # Same account cannot create a duplicate API key name
    dup_res = client.post("/api-keys", json={"name": "secret-cli"})
    assert dup_res.status_code == status.HTTP_409_CONFLICT

    # Another account can use the same name, and cannot revoke the first user's key
    create_account("other_user", "other@1337.ma", xnashPassword)
    assert (
        client.post(
            "/sessions",
            json={"email": "other@1337.ma", "password": xnashPassword},
        ).status_code
        == status.HTTP_201_CREATED
    )
    other_create = client.post("/api-keys", json={"name": "secret-cli"})
    assert other_create.status_code == status.HTTP_201_CREATED

    # Switch back to owner, list keys (no secrets exposed), and revoke by name
    assert (
        client.post(
            "/sessions",
            json={"email": owner["email"], "password": xnashPassword},
        ).status_code
        == status.HTTP_201_CREATED
    )
    list_keys_res = client.get("/api-keys")
    assert list_keys_res.status_code == status.HTTP_200_OK
    listed = list_keys_res.json()
    assert len(listed) == 1
    assert listed[0]["name"] == "secret-cli"
    assert "api_key" not in listed[0]
    assert "key_hash" not in listed[0]

    revoke_res = client.delete("/api-keys/name/secret-cli")
    assert revoke_res.status_code == status.HTTP_204_NO_CONTENT
    assert client.get("/api-keys").json() == []

    # Revoked key no longer authenticates; revoking again returns 404
    assert (
        client.get("/api/v1/posts", headers={"X-API-Key": raw_key}).status_code
        == status.HTTP_401_UNAUTHORIZED
    )
    assert client.delete("/api-keys/name/secret-cli").status_code == status.HTTP_404_NOT_FOUND


def test_api_key_limit_per_account(client: TestClient, sign_as_xnash):
    _session, _account = sign_as_xnash

    for i in range(MAX_API_KEYS_PER_ACCOUNT):
        res = client.post("/api-keys", json={"name": f"key-{i}"})
        assert res.status_code == status.HTTP_201_CREATED, res.text

    limit_res = client.post("/api-keys", json={"name": "key-overflow"})
    assert limit_res.status_code == status.HTTP_409_CONFLICT
    assert f"({MAX_API_KEYS_PER_ACCOUNT})" in limit_res.json()["detail"]

    # Revoking one frees a slot for a new key
    assert client.delete("/api-keys/name/key-0").status_code == status.HTTP_204_NO_CONTENT
    assert client.post("/api-keys", json={"name": "key-replacement"}).status_code == status.HTTP_201_CREATED


def test_search_posts_cursor_pagination_indexes_and_pg_timezones(
    client: TestClient,
    sign_as_xnash,
    db_session: Session,
):
    _, account = sign_as_xnash

    created_ids = []
    for i in range(3):
        res = client.post(
            f"/accounts/{account['id']}/posts",
            data={"content": f"Match keyword #{i}"},
        )
        assert res.status_code == status.HTTP_201_CREATED
        created_ids.append(res.json()["id"])

    client.post(f"/accounts/{account['id']}/posts", data={"content": "Unrelated text"})

    page1 = client.get("/posts", params={"q": "Match keyword", "limit": 2})
    assert page1.status_code == status.HTTP_200_OK
    p1 = page1.json()
    assert [p["id"] for p in p1["posts"]] == [created_ids[2], created_ids[1]]
    assert p1["cursor"] is not None

    page2 = client.get(
        "/posts",
        params={"q": "Match keyword", "limit": 2, "cursor": p1["cursor"]},
    )
    assert page2.status_code == status.HTTP_200_OK
    p2 = page2.json()
    assert [p["id"] for p in p2["posts"]] == [created_ids[0]]
    assert p2["cursor"] is None

    # Verify PostgreSQL timestamps preserve tzinfo on read and round-trip via cursor helpers
    assert client.post(f"/posts/{created_ids[0]}/bookmarks").status_code == status.HTTP_201_CREATED
    soc_id = client.post("/societies", json={"name": "TZ Org", "is_public": True}).json()["id"]

    db_session.expire_all()
    db_post = db_session.get(Post, created_ids[0])
    db_bookmark = db_session.exec(select(Bookmark)).first()
    db_society = db_session.get(Society, soc_id)
    db_member = db_session.exec(select(SocietyMember)).first()

    for ts, row_id in (
        (db_post.created_at, db_post.id),
        (db_bookmark.created_at, db_bookmark.id),
        (db_society.created_at, db_society.id),
        (db_member.joined_at, db_member.id),
    ):
        assert ts.tzinfo is not None
        decoded_ts, decoded_id = decode_cursor(encode_cursor(ts, row_id))
        assert decoded_ts == ts
        assert decoded_id == row_id

    # Verify composite pagination indexes exist in PostgreSQL
    inspector = inspect(db_session.get_bind())
    post_indexes = {idx["name"] for idx in inspector.get_indexes("posts")}
    bookmark_indexes = {idx["name"] for idx in inspector.get_indexes("bookmarks")}
    like_indexes = {idx["name"] for idx in inspector.get_indexes("post_likes")}
    society_indexes = {idx["name"] for idx in inspector.get_indexes("societies")}
    member_indexes = {idx["name"] for idx in inspector.get_indexes("society_members")}

    assert {
        "ix_posts_account_feed",
        "ix_posts_society_feed",
        "ix_posts_parent_created",
    } <= post_indexes
    assert {"ix_bookmarks_account_created", "ix_bookmarks_created_post"} <= bookmark_indexes
    assert {"ix_post_likes_account_post", "ix_post_likes_created_post"} <= like_indexes
    assert {"ix_societies_public_created", "ix_societies_created"} <= society_indexes
    assert {
        "ix_society_members_society_joined",
        "ix_society_members_account_society",
    } <= member_indexes
