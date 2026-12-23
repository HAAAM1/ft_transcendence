from typing import Annotated

from fastapi import APIRouter, HTTPException, Query , status
from sqlmodel import select

from ft_transcendence.app.core.dependencies import CurrentAccountDep, SessionDep
from ft_transcendence.app.features.accounts.service import register_account
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.accounts.schema import AccountCreate, AccountRead, AccountUpdate, PaginatedAccounts, PasswordChange, AccountDelete
from ft_transcendence.app.features.profiles.model import Profile
from ft_transcendence.app.features.authorization.model import Role
from ft_transcendence.app.core.security import hash_password, verify_password
from ft_transcendence.app.common.pagination import decode_cursor, encode_cursor


account_router = APIRouter(prefix="/accounts", tags=["accounts"])


@account_router.post("", response_model=AccountRead, status_code=201)
def create_account(
    account: AccountCreate,
    db: SessionDep,
) -> AccountRead:
    return register_account(db, account)


@account_router.get("/me", response_model=AccountRead)
def read_current_account(
    current_account: CurrentAccountDep,
) -> Account:
    return current_account


@account_router.get("", response_model=PaginatedAccounts)
def get_accounts(
    db: SessionDep,
    current_account: CurrentAccountDep,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
) -> PaginatedAccounts:

    is_admin = current_account.role is not None and current_account.role.name == "ADMIN"

    if not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the administrator can perform this action",
        )
        
    statement = select(Account).order_by(
        Account.created_at,
        Account.id,
    )
    if cursor is not None:
        cursor_created_at, cursor_id = decode_cursor(cursor)

        statement = statement.where(
            (Account.created_at > cursor_created_at)
            | ((Account.created_at == cursor_created_at) & (Account.id > cursor_id))
        )
    statement = statement.limit(limit + 1)
    accounts = db.exec(statement).all()
    has_next = len(accounts) > limit
    accounts = accounts[:limit]

    next_cursor = None
    if has_next:
        last_account = accounts[-1]

        next_cursor = encode_cursor(
            last_account.created_at,
            last_account.id,
        )

    return PaginatedAccounts(
        accounts=accounts,
        cursor=next_cursor,
    )


@account_router.get("/{account_id}", response_model=AccountRead)
def get_account(
    account_id: int,
    current_account: CurrentAccountDep,
) -> Account:
    """Return private account details (including email) only to the account owner."""
    if current_account.id != account_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot view another account's private details",
        )
    return current_account


@account_router.patch("/{account_id}", response_model=AccountRead)
def update_account(
    account_id: int,
    account: AccountUpdate,
    current_account: CurrentAccountDep,
    db: SessionDep,
) -> Account:

    if current_account.id != account_id:
        raise HTTPException(
            status_code=403,
            detail="You cannot update another account",
        )

    if not verify_password(account.password, current_account.password_hash):
        raise HTTPException(
            status_code=401,
            detail="password",
        )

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
    account_id: int,
    current_account: CurrentAccountDep,
    db: SessionDep,
    data: AccountDelete | None = None
) -> None:

    is_admin = current_account.role is not None and current_account.role.name == "ADMIN"

    if current_account.id != account_id:
        if not is_admin:
            raise HTTPException(
                status_code=403,
                detail="You cannot delete another account",
            )

    if not is_admin:
        if (
            data is None
            or not data.password
            or not verify_password(data.password, current_account.password_hash)
        ):
            raise HTTPException(
                status_code=403,
                detail="Incorrect password",
            )
        
    account = db.get(Account, account_id)
    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail= "Account not found"
        )
    
    if  is_admin and current_account.id == account_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="The administrator cannot delete their own account",
        )
    
    db.delete(account)
    db.commit()


@account_router.patch("/{account_id}/password", status_code=204)
def change_password(
    account_id: int,
    payload: PasswordChange,
    current_account: CurrentAccountDep,
    db: SessionDep,
) -> None:
    
    if current_account.id != account_id:
        raise HTTPException(
            status_code=403,
            detail="You cannot change another account's password",
        )
    
    if not verify_password(
        payload.old_password,
        current_account.password_hash,
    ):
        raise HTTPException(
            status_code=400,
            detail="Incorrect old password",
        )
    current_account.password_hash = hash_password(payload.new_password)
    db.add(current_account)
    db.commit()
