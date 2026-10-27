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
    gen : Generator[Session, None, None] = get_session()
    session:Session = next(gen)

    user = Account(
    username="johndoe123",              # min_length=7
    email="john.doe@example.com", 
    firstname="Johnathan",              # min_length=7
    lastname="Smithson",                # min_length=7
    birthdate=datetime(1995, 8, 24, tzinfo=timezone.utc),
    password_hash="hashed_password_string"
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    print(user)
    try :
        next(gen)
    except Exception as e:
        pass

def main():
    create_tables()
    create_account()
if __name__ == "__main__":
    main()