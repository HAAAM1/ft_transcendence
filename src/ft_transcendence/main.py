from ft_transcendence.models.account import AccountCreate
from ft_transcendence.models.profile import Profile
from ft_transcendence.database import create_tables
from datetime import datetime,timezone
from ft_transcendence.models.account import Account
from ft_transcendence.database import get_session
from sqlmodel import Session
from collections.abc import Generator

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