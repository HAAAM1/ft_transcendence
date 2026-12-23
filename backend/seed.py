"""Populate the local development database with a small social feed."""

from secrets import token_urlsafe

from ft_transcendence.app.core.database import engine
from ft_transcendence.app.core.security import hash_password
from ft_transcendence.app.features import registry  # noqa: F401
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.accounts.repository import (
    get_account_by_email,
    get_user_role,
)
from ft_transcendence.app.features.bookmarks.model import Bookmark
from ft_transcendence.app.features.friends.model import Friendship
from ft_transcendence.app.features.friends.schema import FriendshipStatus
from ft_transcendence.app.features.likes.model import PostLike
from ft_transcendence.app.features.messages.model import Conversation, Message
from ft_transcendence.app.features.notifications.model import Notification
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.profiles.model import Profile
from sqlmodel import Session, select


def seed(db: Session) -> None:
    role = get_user_role(db)
    new_logins = {}

    def account(email, name, bio):
        user = get_account_by_email(db, email)
        if user is None:
            password = token_urlsafe(16)
            user = Account(
                email=email,
                password_hash=hash_password(password),
                role=role,
                profile=Profile(display_name=name, bio=bio),
            )
            db.add(user)
            db.flush()
            new_logins[email] = password
        return user

    def ensure(model, **fields):
        row = db.exec(select(model).filter_by(**fields)).first()
        if row is None:
            row = model(**fields)
            db.add(row)
            db.flush()
        return row

    admin = account("admin@admin.com", "Admin", "Table tennis and weekend tournaments.")
    salma = account("seed.salma@example.com", "Salma", "Designer and doubles player.")
    amine = account("seed.amine@example.com", "Amine", "Always up for a rematch.")
    nour = account("seed.nour@example.com", "Nour", "Learning to serve with spin.")
    yanis = account("seed.yanis@example.com", "Yanis", "Chess, coffee and ping-pong.")

    def notify(actor, kind, text, **links):
        ensure(
            Notification,
            user_id=admin.id,
            actor_id=actor.id,
            type=kind,
            title=actor.profile.display_name,
            message=text,
            **links,
        )

    for friend in (salma, amine, nour, yanis):
        pair = [admin.id, friend.id]
        existing = db.exec(
            select(Friendship).where(
                Friendship.requester_id.in_(pair), Friendship.addressee_id.in_(pair)
            )
        ).first()
        if existing is None:
            status = (
                FriendshipStatus.pending
                if friend is yanis
                else FriendshipStatus.accepted
            )
            db.add(
                Friendship(requester_id=friend.id, addressee_id=admin.id, status=status)
            )
            if status == FriendshipStatus.pending:
                notify(friend, "friend_request", "Sent you a friend request.")

    def post(author, text, parent=None):
        return ensure(
            Post, account_id=author.id, content=text, parent_id=parent, society_id=None
        )

    tournament = post(admin, "Saturday doubles at 4! Who still needs a partner?")
    serve = post(admin, "What helped you get a consistent backhand serve?")
    poster = post(
        salma, "I’m making the tournament poster. Team names by Thursday, please!"
    )
    practice = post(
        amine, "Two spots open for practice after class. Beginners welcome."
    )
    spin = post(
        nour, "Finally landed three spin serves in a row. Now to do it in a match."
    )
    chess = post(yanis, "Anyone up for a quick game of chess between rounds?")
    post(salma, "Count me in! I still need a teammate.", tournament.id)
    post(amine, "I can team up with Salma.", tournament.id)
    post(nour, "A shorter toss helped me hit the same spot each time.", serve.id)
    post(admin, "Save me a spot, please.", practice.id)
    post(salma, "Let’s play a blitz game.", chess.id)
    notify(salma, "comment", "Commented on your post.", target_id=tournament.id)
    notify(nour, "comment", "Commented on your post.", target_id=serve.id)

    for item, fans in [
        (tournament, [salma, amine, nour]),
        (serve, [amine, nour]),
        (poster, [admin, amine]),
        (practice, [admin, salma]),
        (spin, [admin, salma, yanis]),
        (chess, [nour]),
    ]:
        for fan in fans:
            ensure(PostLike, post_id=item.id, account_id=fan.id)
    notify(amine, "like", "Liked your post.", target_id=tournament.id)
    for item in (poster, practice):
        ensure(Bookmark, post_id=item.id, account_id=admin.id)

    for friend, question, reply, follow_up in [
        (
            salma,
            "Is the poster ready?",
            "Almost! I just need the team names.",
            "Can you send yours?",
        ),
        (
            amine,
            "Still playing after class?",
            "Yes, I booked the table.",
            "See you at five!",
        ),
        (
            nour,
            "Want to practice serves?",
            "Sure, I’ll bring the balls.",
            "Which table are you at?",
        ),
    ]:
        first, second = sorted((admin.id, friend.id))
        chat = ensure(Conversation, user1_id=first, user2_id=second)
        for sender, text in [(admin, question), (friend, reply), (friend, follow_up)]:
            ensure(Message, conversation_id=chat.id, sender_id=sender.id, content=text)
        notify(friend, "message", "Sent you a message.", conversation_id=chat.id)

    db.commit()
    print("Demo feed and conversations ready for admin@admin.com.")
    for email, password in new_logins.items():
        print(f"New local account {email} — password {password}")


if __name__ == "__main__":
    engine.echo = False
    with Session(engine) as session:
        seed(session)
