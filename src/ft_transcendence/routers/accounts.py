from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from ft_transcendence.utils.security import hash_password
from ft_transcendence.models.profile import Profile
from ft_transcendence.database import get_db
from ft_transcendence.models.account import (
    Account,
    AccountCreate,
    AccountRead,
    AccountUpdate,
    PaginatedAccounts,
    PasswordChange,
)

account_router = APIRouter(prefix="/accounts", tags=["accounts"])

@account_router.post("", response_model=AccountRead, status_code=201)
def create_account(
    account: AccountCreate, db: Session = Depends(get_db)
) -> AccountRead:
    statement = select(Account).where(Account.email == account.email)
    existing_account = db.exec(statement).first()
    if existing_account is not None:
        raise HTTPException(
            status_code=409,
            detail="Email already registered",  
        )
    new_account = Account(
        email=account.email,
        password_hash=hash_password(account.password),
        profile=Profile(
            display_name=account.display_name,
        ),
    )
    db.add(new_account)
    db.commit()
    db.refresh(new_account)
    return new_account


@account_router.get("", response_model=PaginatedAccounts)
def get_accounts(cursor: str | None = None) -> PaginatedAccounts:
    """Retrieve accounts after cursor (id, created_at)"""


@account_router.get("/{account_id}", response_model=AccountRead)
def get_account(account_id: str) -> AccountRead:
    """Retrieve a single account by ID."""


@account_router.patch("/{account_id}", response_model=AccountRead)
def update_account(account_id: str, account: AccountUpdate) -> AccountRead:
    """Update an existing account."""


@account_router.delete("/{account_id}", status_code=204)
def delete_account(account_id: str) -> None:
    """Delete an account by ID."""


@account_router.patch("/{account_id}/password", status_code=204)
def change_password(account_id: str, payload: PasswordChange) -> None:
    """Change an account's password."""
