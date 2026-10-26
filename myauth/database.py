from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base , sessionmaker

engine = create_engine("sqlite:///./users.db")
Base = declarative_base()
DBSession = sessionmaker(bind=engine)

def get_db():
    db = DBSession()
    try:
        yield db
    finally:
        db.close()
