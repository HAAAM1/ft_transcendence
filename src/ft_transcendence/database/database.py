from sqlmodel import SQLModel, create_engine
import ft_transcendence.models

engine = create_engine("sqlite:///database.db")

SQLModel.metadata.create_all(engine)
