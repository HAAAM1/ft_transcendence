import base64
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select

from ft_transcendence.database import get_db
from ft_transcendence.models.account import (
    Account,
    AccountCreate,
    AccountRead,
    AccountUpdate,
    PaginatedAccounts,
    PasswordChange,
)
from ft_transcendence.models.profile import Profile
from ft_transcendence.utils.security import (
    get_current_account,
    hash_password,
    verify_password,
)


def decode_cursor(cursor: str) -> tuple[datetime, str]:
    try:
        decoded = base64.b64decode(
            cursor,
            altchars=b"-_",
            validate=True,
        ).decode()

        created_at_str, account_id = decoded.split("|")

        cursor_created_at = datetime.fromisoformat(created_at_str)
<<<<<<< HEAD
=======
        if cursor_created_at.tzinfo is None:
            raise ValueError
>>>>>>> integration/backend-router

        if not account_id:
            raise ValueError

        return cursor_created_at, account_id
<<<<<<< HEAD
    except (ValueError):
=======
    except ValueError:
>>>>>>> integration/backend-router
        raise HTTPException(
            status_code=400,
            detail="Invalid cursor",
        )


def encode_cursor(created_at: datetime, account_id: str) -> str:
    value = f"{created_at.isoformat()}|{account_id}"

    encoded = base64.urlsafe_b64encode(value.encode()).decode()

    return encoded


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
def get_accounts(
    cursor: str | None = None,
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
) -> PaginatedAccounts:
    statement = select(Account).order_by(
        Account.created_at,
        Account.id,
    )
<<<<<<< HEAD

=======
>>>>>>> integration/backend-router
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
<<<<<<< HEAD
=======

>>>>>>> integration/backend-router
    return PaginatedAccounts(
        accounts=accounts,
        cursor=next_cursor,
    )

<<<<<<< HEAD

=======
>>>>>>> integration/backend-router
@account_router.get("/{account_id}", response_model=AccountRead)
def get_account(account_id: str, db: Session = Depends(get_db)) -> AccountRead:
    account = db.get(Account, account_id)

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Account not found",
        )
    return account

<<<<<<< HEAD

=======
>>>>>>> integration/backend-router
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

<<<<<<< HEAD

=======
>>>>>>> integration/backend-router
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

<<<<<<< HEAD

=======
>>>>>>> integration/backend-router
@account_router.patch("/{account_id}/password", status_code=204)
def change_password(
    account_id: str,
    payload: PasswordChange,
    current_account: Account = Depends(get_current_account),
    db: Session = Depends(get_db),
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
