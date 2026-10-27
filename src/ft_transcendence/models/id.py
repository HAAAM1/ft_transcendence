from sqlmodel import Field
from sqlmodel import SQLModel
from sqlalchemy import text

class IdUuid(SQLModel):
      id: str | None = Field(
        default=None,
        primary_key=True,
        #for sqlit only
        sa_column_kwargs={
            "server_default":text("gen_random_uuid()")
        }
    )