from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from ft_transcendence.models.profile import Profile
from ft_transcendence.database import get_db
from ft_transcendence.utils.security import (
    hash_password,
    get_current_account,
)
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

@account_router.get("/me", response_model=AccountRead)
def read_current_account(
    current_account: Account = Depends(get_current_account),
) -> Account:
    return current_account

@account_router.get("", response_model=PaginatedAccounts)
def get_accounts(cursor: str | None = None) -> PaginatedAccounts:
    """Retrieve accounts after cursor (id, created_at)"""


@account_router.get("/{account_id}", response_model=AccountRead)
def get_account(account_id: str) -> AccountRead:
    """Retrieve a single account by ID."""


@account_router.patch("/{account_id}", response_model=AccountRead)
def update_account(
    account_id: str,
    account: AccountUpdate,
    current_account: Account = Depends(get_current_account),
    db: Session = Depends(get_db),
) -> Account:
    
    if current_account.id != account_id:
        raise HTTPException(
            status_code=403,
            detail="You cannot update another account",
        )
    
    if account.email is not None:
        statement = select(Account).where(
            Account.email == account.email,
            Account.id != account_id,
        )
    existing_account = db.exec(statement).first()
    if existing_account is not None:
            raise HTTPException(
                status_code=409,
                detail="Email already registered",
            )
    current_account.email = account.email
    db.add(current_account)
    db.commit()
    db.refresh(current_account)

    return current_account

@account_router.delete("/{account_id}", status_code=204)
def delete_account(
    account_id: str,
    current_account: Account = Depends(get_current_account),
    db: Session = Depends(get_db),
) -> None:

    if current_account.id != account_id:
        raise HTTPException(
            status_code=403,
            detail="You cannot delete another account",
        )

    db.delete(current_account)
    db.commit()


@account_router.patch("/{account_id}/password", status_code=204)
def change_password(account_id: str, payload: PasswordChange) -> None:
    """Change an account's password."""
