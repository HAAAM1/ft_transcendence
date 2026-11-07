from fastapi import FastAPI
from ft_transcendence.models.account import AccountCreate
from ft_transcendence.models.profile import Profile
from ft_transcendence.database import create_tables
from datetime import datetime,timezone
from ft_transcendence.models.account import Account
from ft_transcendence.database import get_session
from sqlmodel import Session
from collections.abc import Generator
from ft_transcendence.routers.accounts import account_router
from ft_transcendence.routers.comments import comment_router
from ft_transcendence.routers.conversations import conversation_router
from ft_transcendence.routers.friendships import router as friendship_router
from ft_transcendence.routers.messages import direct_router, message_router
from ft_transcendence.routers.post_likes import post_like_router
from ft_transcendence.routers.posts import post_router, post_search_router
from ft_transcendence.routers.profiles import profile_router, search_router


app = FastAPI()
app.include_router(account_router)
app.include_router(profile_router)
app.include_router(search_router)
app.include_router(post_router)
app.include_router(post_search_router)
app.include_router(post_like_router)
app.include_router(comment_router)
app.include_router(friendship_router)
app.include_router(conversation_router)
app.include_router(direct_router)
app.include_router(message_router)


def create_account():
    """
        a demo on how to create an account  
    """
    with get_session() as session:
        profile = Profile(
        firstname="Johnathan",              # min_length=7
        lastname="Smithson",                # min_length=7
        )
        validated_data = AccountCreate(
            birthdate=datetime(2006, 8, 24),
            username="johndoe123",
            email="john.doe@example.com", 
            password="supersecretpassword123"
        )

        user = Account(
            **validated_data.model_dump(exclude={"password"}),
            password_hash="hashed_password_string",
            profile=profile
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        print(user)

def main():
    create_tables()
    create_account()
if __name__ == "__main__":
    main()
