from sqlmodel import SQLModel


class AuthStatusRead(SQLModel):
    authenticated: bool
    account_id: int
    role: str | None
