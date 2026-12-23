"""Populate the local development database with demo accounts via make seed."""

import secrets

from sqlmodel import Session

from ft_transcendence.app.core.database import get_session
from ft_transcendence.app.features import registry  # noqa: F401
from ft_transcendence.app.features.accounts.repository import get_account_by_email
from ft_transcendence.app.features.accounts.schema import AccountCreate
from ft_transcendence.app.features.accounts.service import register_account
from ft_transcendence.app.features.friends.model import Friendship
from ft_transcendence.app.features.friends.repository import get_between_accounts
from ft_transcendence.app.features.friends.schema import FriendshipStatus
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
    for index, account_id in enumerate(account_ids):
        topic = topics[index % len(topics)]
        content = f"Anyone up for {topic} this weekend? Let's meet at table {index + 1} to plan."
        posts = list_account_posts_statement(account_id).where(Post.content == content)
        if db.exec(posts.limit(1)).first() is None:
            db.add(Post(account_id=account_id, content=content))

        # Connect each user to the next two, wrapping around at the end.
        for offset in (1, 2):
            friend_id = account_ids[(index + offset) % len(account_ids)]
            if get_between_accounts(db, account_id, friend_id) is None:
                db.add(Friendship(
                    requester_id=account_id,
                    addressee_id=friend_id,
                    status=FriendshipStatus.accepted,
                ))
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

    print(f"Created {created} accounts. Skipped {ACCOUNT_COUNT - created} existing accounts.")


if __name__ == "__main__":
    main()
