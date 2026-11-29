from sqlmodel import Field
from sqlmodel import SQLModel
from sqlalchemy import text
<<<<<<< HEAD

class IdUuid:
      id: str | None = Field(
        default=None,
        primary_key=True,
        #for sqlit only
        sa_column_kwargs={
            "server_default":text("gen_random_uuid()")
        }
    )
=======
import uuid

class IdUuid:
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
     
>>>>>>> integration/backend-router
