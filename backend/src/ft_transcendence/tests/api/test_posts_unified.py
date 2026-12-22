from io import BytesIO

from fastapi import status
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import inspect
from sqlmodel import Session, select

from ft_transcendence.app.features.bookmarks.model import Bookmark
from ft_transcendence.app.features.likes.model import PostLike
from ft_transcendence.app.features.posts.model import Post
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
    assert post_data["comment_count"] == 0
    assert post_data["attachment_url"] == f"/posts/{post_id}/attachement"
    att_res = client.get(post_data["attachment_url"])
    assert att_res.status_code == status.HTTP_200_OK
    assert att_res.headers["content-type"] == "image/png"

    # 2. Create a comment on the post via /posts/{post_id}/comments
    comment_res = client.post(
        f"/posts/{post_id}/comments",
        json={"content": "First comment"},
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
        json={"content": "Nested comment"},
    )
    assert nested_res.status_code == status.HTTP_201_CREATED, nested_res.text
    nested_data = nested_res.json()
    nested_id = nested_data["id"]
    assert nested_data["parent_id"] == comment_id

    # 4. Create a deeper nested comment via /posts/{nested_id}/comments
    deep_res = client.post(
        f"/posts/{nested_id}/comments",
        json={"content": "Deep nested comment"},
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
        json={"content": "Secret comment"},
    )
    assert comment_res.status_code == status.HTTP_201_CREATED, comment_res.text
    comment_data = comment_res.json()
    assert comment_data["society_id"] == society_id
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
        client.post(f"/posts/{soc_post_id}/comments", json={"content": "Intrude"}).status_code
        == status.HTTP_403_FORBIDDEN
    )
    assert client.get("/societies").json()["societies"] == []
    assert client.get(f"/accounts/{_owner['id']}/posts/liked").json()["posts"] == []
    assert client.get("/accounts/999999/posts/liked").status_code == status.HTTP_404_NOT_FOUND


def test_public_api_posts_and_validation(client: TestClient, sign_as_xnash):
    _session, _account = sign_as_xnash
    key_res = client.post("/api-keys", json={"name": "test-key"})
    assert key_res.status_code == status.HTTP_201_CREATED, key_res.text
    raw_key = key_res.json()["api_key"]
    headers = {"X-API-Key": raw_key}

    create_res = client.post("/api/v1/posts", json={"content": "API post"}, headers=headers)
    assert create_res.status_code == status.HTTP_201_CREATED, create_res.text
    post_id = create_res.json()["id"]

    # PUT /api/v1/posts/{post_id} must reject null/empty content
    bad_put = client.put(f"/api/v1/posts/{post_id}", json={}, headers=headers)
    assert bad_put.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

    good_put = client.put(
        f"/api/v1/posts/{post_id}",
        json={"content": "Updated API post"},
        headers=headers,
    )
    assert good_put.status_code == status.HTTP_200_OK
    assert good_put.json()["content"] == "Updated API post"

    list_res = client.get("/api/v1/posts", headers=headers)
    assert list_res.status_code == status.HTTP_200_OK
    assert [p["id"] for p in list_res.json()["posts"]] == [post_id]

    del_res = client.delete(f"/api/v1/posts/{post_id}", headers=headers)
    assert del_res.status_code == status.HTTP_204_NO_CONTENT
