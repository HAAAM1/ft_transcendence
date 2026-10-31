from fastapi import APIRouter

from ft_transcendence.models.account import AccountCreate, AccountRead, AccountUpdate, PasswordChange


router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.post("", response_model=AccountRead, status_code=201)
def create_account(account: AccountCreate) -> AccountRead:
    """Validate the information required to create an account."""
    return AccountRead.model_validate(account)


@router.get("", response_model=list[AccountRead])
def get_accounts() -> list[AccountRead]:
    """Retrieve all accounts."""
    return []


@router.get("/{account_id}", response_model=AccountRead)
def get_account(account_id: str) -> AccountRead:
    """Retrieve a single account by ID."""
    return {"account_id": account_id}


@router.patch("/{account_id}", response_model=AccountRead)
def update_account(account_id: str, account: AccountUpdate) -> AccountRead:
    """Update an existing account."""
    return {"account_id": account_id}


@router.delete("/{account_id}", status_code=204)
def delete_account(account_id: str) -> None:
    """Delete an account by ID."""
    pass


@router.patch("/{account_id}/password", status_code=204)
def change_password(account_id: str, payload: PasswordChange) -> None:
    """Change an account's password."""
    pass
