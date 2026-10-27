from sqlmodel import SQLModel, create_engine
import ft_transcendence.models
from sqlalchemy import URL
from ft_transcendence.config import get_settings 

url = URL.create(
    drivername=get_settings().db_drivername,
    username=get_settings().db_user,
    password=get_settings().db_password,
    host=get_settings().db_host,
    database=get_settings().db_name
)
engine = create_engine(url)

def create_tables():
    SQLModel.metadata.create_all(engine)
if __name__ == "__main__":
    print("creating tables ....")
    create_tables()
