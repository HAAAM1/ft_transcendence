from sqlmodel import Field
from sqlmodel import SQLModel
from sqlalchemy import text
import uuid

class IdUuid:
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
     