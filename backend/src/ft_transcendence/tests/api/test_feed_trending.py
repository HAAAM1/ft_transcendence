from datetime import timedelta

from fastapi import status
from fastapi.testclient import TestClient
from sqlmodel import Session

from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.tests.conftest import xnashPassword


def test_trending_feed_includes_bookmarks_nested_replies_and_pagination(
    client: TestClient,
    create_account,
    sign_as_xnash,
    db_session: Session,
):
    _, owner = sign_as_xnash
    user_b = create_account("user_b", "user_b@1337.ma", xnashPassword)
    user_c = create_account("user_c", "user_c@1337.ma", xnashPassword)

    # Create 3 top-level public posts as owner
    p_like = client.post(
        f"/accounts/{owner['id']}/posts",
        data={"content": "Liked post"},
    ).json()["id"]
    p_bookmark = client.post(
        f"/accounts/{owner['id']}/posts",
        data={"content": "Bookmarked post"},
    ).json()["id"]
    p_nested = client.post(
        f"/accounts/{owner['id']}/posts",
        data={"content": "Nested discussion post"},
    ).json()["id"]
    p_no_engagement = client.post(
        f"/accounts/{owner['id']}/posts",
        data={"content": "Zero engagement post"},
    ).json()["id"]

    # Also create a society post that must never appear in /feed/trending
    soc_id = client.post(
        "/societies",
        json={"name": "Trending Soc", "is_public": True},
    ).json()["id"]
    soc_post_id = client.post(
        f"/societies/{soc_id}/posts",
        data={"content": "Society post"},
    ).json()["id"]
    assert client.post(f"/posts/{soc_post_id}/bookmarks").status_code == status.HTTP_201_CREATED

    # p_like: 1 like => score 1
    assert client.post(f"/posts/{p_like}/likes").status_code == status.HTTP_201_CREATED

    # p_bookmark: 1 bookmark => score 1 (created after p_like, so wins tie-breaker)
    assert client.post(f"/posts/{p_bookmark}/bookmarks").status_code == status.HTTP_201_CREATED

    # Create an old (>48h) comment directly in DB on p_nested by owner,
    # then a recent nested reply by user_b, and a deeper nested reply by user_c.
    # Only the 2 recent commenters (user_b, user_c) count => 2 * 2 = score 4!
    old_comment = Post(
        account_id=owner["id"],
        parent_id=p_nested,
        content="Old parent comment",
        created_at=time_now() - timedelta(hours=72),
    )
    db_session.add(old_comment)
    db_session.commit()
    db_session.refresh(old_comment)

    assert (
        client.post(
            "/sessions",
            json={"email": user_b["email"], "password": xnashPassword},
        ).status_code
        == status.HTTP_201_CREATED
    )
    reply_b = client.post(
        f"/posts/{old_comment.id}/comments",
        data={"content": "Recent nested reply by B"},
    )
    assert reply_b.status_code == status.HTTP_201_CREATED
    reply_b_id = reply_b.json()["id"]

    # Same user replying again should still count once (distinct account_id)
    assert (
        client.post(
            f"/posts/{reply_b_id}/comments",
            data={"content": "Second reply by B"},
        ).status_code
        == status.HTTP_201_CREATED
    )

    assert (
        client.post(
            "/sessions",
            json={"email": user_c["email"], "password": xnashPassword},
        ).status_code
        == status.HTTP_201_CREATED
    )
    assert (
        client.post(
            f"/posts/{reply_b_id}/comments",
            data={"content": "Deep nested reply by C"},
        ).status_code
        == status.HTTP_201_CREATED
    )

    # Expected order: p_nested (4) > p_bookmark (1, newer) > p_like (1, older)
    # p_no_engagement and soc_post_id must be excluded
    all_res = client.get("/feed/trending", params={"limit": 10})
    assert all_res.status_code == status.HTTP_200_OK
    ranked_ids = [post["id"] for post in all_res.json()["posts"]]
    assert ranked_ids == [p_nested, p_bookmark, p_like]
    assert p_no_engagement not in ranked_ids
    assert soc_post_id not in ranked_ids

    # Verify ranked cursor pagination with limit=1
    page1 = client.get("/feed/trending", params={"limit": 1}).json()
    assert [p["id"] for p in page1["posts"]] == [p_nested]
    assert page1["cursor"] is not None

    page2 = client.get(
        "/feed/trending",
        params={"limit": 1, "cursor": page1["cursor"]},
    ).json()
    assert [p["id"] for p in page2["posts"]] == [p_bookmark]
    assert page2["cursor"] is not None

    page3 = client.get(
        "/feed/trending",
        params={"limit": 1, "cursor": page2["cursor"]},
    ).json()
    assert [p["id"] for p in page3["posts"]] == [p_like]
    assert page3["cursor"] is None
