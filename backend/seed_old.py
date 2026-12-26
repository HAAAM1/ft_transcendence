"""Populate the local development database with demo accounts via make seed."""

import secrets

from datetime import timedelta

from sqlmodel import Session, select

from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.core.database import get_session
from ft_transcendence.app.features import registry  # noqa: F401
from ft_transcendence.app.features.accounts.repository import get_account_by_email
from ft_transcendence.app.features.accounts.schema import AccountCreate
from ft_transcendence.app.features.accounts.service import register_account
from ft_transcendence.app.features.friends.model import Friendship
from ft_transcendence.app.features.friends.repository import get_between_accounts
from ft_transcendence.app.features.friends.schema import FriendshipStatus
from ft_transcendence.app.features.friends.service import dismiss_request_notification
from ft_transcendence.app.features.likes.model import PostLike
from ft_transcendence.app.features.feed.repository import get_accepted_friend_ids
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.posts.repository import list_account_posts_statement


ACCOUNT_COUNT = 100
DEMO_PASSWORDS = {
    1: "Cedar-River-41!",
    2: "Atlas-Moon-52!",
    3: "Olive-Star-63!",
}


def seed_activity(db: Session, account_ids: list[int]) -> None:
    topics = ("chess", "table tennis", "photography", "hiking", "board games")
    now = time_now()
    for index, account_id in enumerate(account_ids):
        topic = topics[index % len(topics)]
        contents = (
            f"Anyone up for {topic} this weekend? Let's meet at table {index + 1} to plan.",
            f"I'm getting into {topic}. What do you wish you'd known when you started?",
            f"We have room for one more at our next {topic} meetup. Who's interested?",
            f"Putting together a beginner's guide to {topic}. Send me your favorite resources!",
            f"Thanks to everyone who joined us for {topic} yesterday. Same time next week?",
        )
        author_posts = list_account_posts_statement(account_id)
        for number, content in enumerate(contents):
            post = db.exec(author_posts.where(Post.content == content).limit(1)).first()
            if post is None:
                post = Post(account_id=account_id, content=content)
                db.add(post)
                db.flush()

            # Trending counts recent engagement. Refresh this demo reaction on reruns.
            liker_id = account_ids[(index + number + 1) % len(account_ids)]
            like = db.exec(select(PostLike).where(
                PostLike.post_id == post.id, PostLike.account_id == liker_id,
            )).first()
            if like is None:
                db.add(PostLike(post_id=post.id, account_id=liker_id, created_at=now))
            elif like.created_at < now - timedelta(hours=47):
                like.created_at = now

        for offset in range(1, 7):
            friend_id = account_ids[(index + offset) % len(account_ids)]
            friendship = get_between_accounts(db, account_id, friend_id)
            if friendship is None:
                db.add(Friendship(
                    requester_id=account_id,
                    addressee_id=friend_id,
                    status=FriendshipStatus.accepted,
                ))
            elif friendship.status == FriendshipStatus.pending:
                dismiss_request_notification(db, friendship)
                friendship.status = FriendshipStatus.accepted
    db.commit()


def main():
    created = 0
    account_ids = []
    with get_session() as db:
        for number in range(1, ACCOUNT_COUNT + 1):
            label = f"{number:03d}"
            email = f"demo{label}@example.com"
            account = get_account_by_email(db, email)
            if account is not None:
                account_ids.append(account.id)
                continue

            password = DEMO_PASSWORDS.get(number) or secrets.token_urlsafe(24)
            account = register_account(db, AccountCreate(
                email=email,
                display_name=f"Demo User {label}",
                password=password,
            ))
            account_ids.append(account.id)
            created += 1
            if number in DEMO_PASSWORDS:
                print(f"Created {email} with password {password}", flush=True)
        seed_activity(db, account_ids)
        for number in DEMO_PASSWORDS:
            account_id = account_ids[number - 1]
            friends = get_accepted_friend_ids(db, account_id)
            print(f"demo{number:03d}@example.com: {len(friends)} accepted friends.")

    print(f"Created {created} accounts. Skipped {ACCOUNT_COUNT - created} existing accounts.")


if __name__ == "__main__":
    main()
