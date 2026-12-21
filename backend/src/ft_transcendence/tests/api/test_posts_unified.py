from io import BytesIO

from fastapi import status
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import inspect
from sqlmodel import Session, select

from ft_transcendence.app.features.bookmarks.model import Bookmark
from ft_transcendence.app.features.likes.model import PostLike
from ft_transcendence.app.features.posts.model import Post, PostDepth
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


def test_unified_posts_comments_replies_likes_bookmarks_and_cascade(
    client: TestClient,
    sign_as_xnash,
    db_session: Session,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    _, account = sign_as_xnash
    account_id = account["id"]

    # 1. Create a top-level post
    post_res = client.post(
        f"/accounts/{account_id}/posts",
        data={"content": "Top level post"},
    )
    assert post_res.status_code == status.HTTP_201_CREATED, post_res.text
    post_data = post_res.json()
    post_id = post_data["id"]
    assert post_data["parent_id"] is None
    assert post_data["depth"] == PostDepth.POST
    assert post_data["comment_count"] == 0

    # 2. Create a comment via /posts/{post_id}/comments
    comment_res = client.post(
        f"/posts/{post_id}/comments",
        json={"content": "First comment"},
    )
    assert comment_res.status_code == status.HTTP_201_CREATED, comment_res.text
    comment_data = comment_res.json()
    comment_id = comment_data["id"]
    assert comment_data["parent_id"] == post_id
    assert comment_data["depth"] == PostDepth.COMMENT
    assert comment_data["like_count"] == 0
    assert comment_data["comment_count"] == 0
    assert comment_data["liked_by_me"] is False
    assert comment_data["bookmarked_by_me"] is False

    # 3. Create a reply via /comments/{comment_id}/replies
    reply_res = client.post(
        f"/comments/{comment_id}/replies",
        json={"content": "First reply"},
    )
    assert reply_res.status_code == status.HTTP_201_CREATED, reply_res.text
    reply_data = reply_res.json()
    reply_id = reply_data["id"]
    assert reply_data["parent_id"] == comment_id
    assert reply_data["depth"] == PostDepth.REPLY

    # 4. Create a reply with an image attachment directly via /accounts/{account_id}/posts
    img_reply_res = client.post(
        f"/accounts/{account_id}/posts",
        data={"content": "Reply with image", "parent_id": str(comment_id)},
        files={"file": ("reply.png", _make_png_bytes(), "image/png")},
    )
    assert img_reply_res.status_code == status.HTTP_201_CREATED, img_reply_res.text
    img_reply_data = img_reply_res.json()
    assert img_reply_data["parent_id"] == comment_id
    assert img_reply_data["depth"] == PostDepth.REPLY
    assert img_reply_data["attachment_url"] == f"/posts/{img_reply_data['id']}/attachement"
    att_res = client.get(img_reply_data["attachment_url"])
    assert att_res.status_code == status.HTTP_200_OK
    assert att_res.headers["content-type"] == "image/png"

    # 5. Depth rules strictly separate posts, comments, and replies
    assert (
        client.post(f"/comments/{post_id}/replies", json={"content": "Should fail"}).status_code
        == status.HTTP_404_NOT_FOUND
    )
    assert (
        client.post(f"/posts/{comment_id}/comments", json={"content": "Should fail"}).status_code
        == status.HTTP_404_NOT_FOUND
    )
    assert (
        client.post(f"/comments/{reply_id}/replies", json={"content": "Should fail"}).status_code
        == status.HTTP_404_NOT_FOUND
    )
    assert (
        client.post(
            f"/accounts/{account_id}/posts",
            data={"content": "Too deep", "parent_id": str(reply_id)},
        ).status_code
        == status.HTTP_400_BAD_REQUEST
    )

    # 6. Like and bookmark the comment and the reply using the posts endpoints
    for target_id in (comment_id, reply_id):
        like_res = client.post(f"/posts/{target_id}/likes")
        assert like_res.status_code == status.HTTP_201_CREATED, like_res.text
        assert like_res.json() == {"post_id": target_id, "like_count": 1}

        bookmark_res = client.post(f"/posts/{target_id}/bookmarks")
        assert bookmark_res.status_code == status.HTTP_201_CREATED, bookmark_res.text
        assert bookmark_res.json() == {"post_id": target_id, "bookmarked": True}

    # 7. Verify GET /posts/{id} returns hydrated comment & reply
    fetched_comment = client.get(f"/posts/{comment_id}")
    assert fetched_comment.status_code == status.HTTP_200_OK
    assert fetched_comment.json()["like_count"] == 1
    assert fetched_comment.json()["comment_count"] == 2
    assert fetched_comment.json()["liked_by_me"] is True
    assert fetched_comment.json()["bookmarked_by_me"] is True
    assert fetched_comment.json()["parent_id"] == post_id

    # 8. Verify GET /posts/{post_id}/comments and GET /comments/{comment_id}/replies
    comments_list = client.get(f"/posts/{post_id}/comments")
    assert comments_list.status_code == status.HTTP_200_OK
    assert len(comments_list.json()["posts"]) == 1
    assert comments_list.json()["posts"][0]["id"] == comment_id
    assert comments_list.json()["posts"][0]["liked_by_me"] is True
    assert comments_list.json()["posts"][0]["bookmarked_by_me"] is True
    assert comments_list.json()["posts"][0]["comment_count"] == 2

    single_comment = client.get(f"/posts/{post_id}/comments/{comment_id}")
    assert single_comment.status_code == status.HTTP_200_OK
    assert single_comment.json()["id"] == comment_id

    replies_list = client.get(f"/comments/{comment_id}/replies")
    assert replies_list.status_code == status.HTTP_200_OK
    replies_posts = replies_list.json()["posts"]
    assert [item["id"] for item in replies_posts] == [reply_id, img_reply_data["id"]]
    assert replies_posts[0]["liked_by_me"] is True
    assert replies_posts[0]["bookmarked_by_me"] is True

    single_reply = client.get(f"/comments/{comment_id}/replies/{reply_id}")
    assert single_reply.status_code == status.HTTP_200_OK
    assert single_reply.json()["id"] == reply_id

    # 9. Verify account posts list, search, and trending only surface top-level posts
    account_posts = client.get(f"/accounts/{account_id}/posts")
    assert account_posts.status_code == status.HTTP_200_OK
    assert [item["id"] for item in account_posts.json()["posts"]] == [post_id]
    assert account_posts.json()["posts"][0]["comment_count"] == 1

    search_res = client.get("/posts", params={"q": "First"})
    assert search_res.status_code == status.HTTP_200_OK
    assert search_res.json()["posts"] == []

    search_top = client.get("/posts", params={"q": "Top level"})
    assert search_top.status_code == status.HTTP_200_OK
    assert [item["id"] for item in search_top.json()["posts"]] == [post_id]

    trending_res = client.get("/feed/trending")
    assert trending_res.status_code == status.HTTP_200_OK
    assert [item["id"] for item in trending_res.json()["posts"]] == [post_id]

    # 10. Verify liked and bookmarked lists include liked/bookmarked comment and reply with parent_id
    liked_res = client.get(f"/accounts/{account_id}/posts/liked")
    assert liked_res.status_code == status.HTTP_200_OK
    assert {item["id"] for item in liked_res.json()["posts"]} == {comment_id, reply_id}

    bookmarks_res = client.get("/bookmarks")
    assert bookmarks_res.status_code == status.HTTP_200_OK
    assert {item["id"] for item in bookmarks_res.json()["posts"]} == {comment_id, reply_id}

    # 11. Verify deleting the top-level post cascades to comments, replies, likes, and bookmarks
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
    # Owner creates a private society and a post inside it
    _, owner = sign_as_xnash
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

    # Society post count and list only count top-level posts, not comments
    soc_detail = client.get(f"/societies/{society_id}")
    assert soc_detail.status_code == status.HTTP_200_OK
    assert soc_detail.json()["post_count"] == 1

    soc_posts = client.get(f"/societies/{society_id}/posts")
    assert soc_posts.status_code == status.HTTP_200_OK
    assert [p["id"] for p in soc_posts.json()["posts"]] == [soc_post_id]

    # Log in as an outsider account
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
