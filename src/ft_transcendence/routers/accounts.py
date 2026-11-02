from fastapi import APIRouter

from ft_transcendence.models.account import (
    AccountCreate, 
    AccountRead, 
    AccountUpdate,
    PasswordChange,
    PaginatedAccounts 
    )


account_router = APIRouter(prefix="/accounts", tags=["accounts"])


@account_router.post("", response_model=AccountRead, status_code=201)
def create_account(account: AccountCreate) -> AccountRead:
    """Validate the information required to create an account."""
    pass


@account_router.get("", response_model=PaginatedAccounts)
def get_accounts(cursor : str | None = None) -> PaginatedAccounts:
    """Retrieve accounts after cursor (id, created_at)"""
    pass


@account_router.get("/{account_id}", response_model=AccountRead)
def get_account(account_id: str) -> AccountRead:
    """Retrieve a single account by ID."""
    pass


@account_router.patch("/{account_id}", response_model=AccountRead)
def update_account(account_id: str, account: AccountUpdate) -> AccountRead:
    """Update an existing account."""
    pass


@account_router.delete("/{account_id}", status_code=204)
def delete_account(account_id: str) -> None:
    """Delete an account by ID."""
    pass


@account_router.patch("/{account_id}/password", status_code=204)
def change_password(account_id: str, payload: PasswordChange) -> None:
    """Change an account's password."""
    pass
