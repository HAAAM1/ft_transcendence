import base64
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query , Request , status
from sqlmodel import select

from ft_transcendence.database import USER_ROLE_NAME
from ft_transcendence.dependencies import CurrentAccountDep, SessionDep , set_location
from ft_transcendence.models.account import (
    Account,
    AccountCreate,
    AccountRead,
    AccountUpdate,
    PaginatedAccounts,
    PasswordChange,
    AccountDelete
)
from ft_transcendence.models.profile import Profile
from ft_transcendence.models.session_location import SessionLocation , LocationStatus
from ft_transcendence.models.role import Role
from ft_transcendence.utils.security import hash_password, verify_password


def decode_cursor(cursor: str) -> tuple[datetime, int]:
    try:
        decoded = base64.b64decode(
            cursor,
            altchars=b"-_",
            validate=True,
        ).decode()

        created_at_str, account_id_str = decoded.split("|")

        cursor_created_at = datetime.fromisoformat(created_at_str)
        if cursor_created_at.tzinfo is None:
            raise ValueError

        account_id = int(account_id_str)

        return cursor_created_at, account_id
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid cursor",
        )


def encode_cursor(created_at: datetime, account_id: int) -> str:
    value = f"{created_at.isoformat()}|{account_id}"

    encoded = base64.urlsafe_b64encode(value.encode()).decode()

    return encoded


account_router = APIRouter(prefix="/accounts", tags=["accounts"])


@account_router.post("", response_model=AccountRead, status_code=201)
def create_account(
    account: AccountCreate,
    db: SessionDep,
    request: Request
) -> AccountRead:
    statement = select(Account).where(Account.email == account.email)
    existing_account = db.exec(statement).first()
    if existing_account is not None:
        raise HTTPException(
            status_code=409,
            detail="Email already registered",
        )
    user_role = db.exec(select(Role).where(Role.name == USER_ROLE_NAME)).one()
    new_account = Account(
        email=account.email,
        password_hash=hash_password(account.password),
        role=user_role,
        profile=Profile(
            display_name=account.display_name,
        ),
    )

    client_ip = request.client.host if request.client else None
    session_location = SessionLocation(
                    status=LocationStatus.created
                )
    
    set_location(
        client_ip,
        db,
        session_location 
    )
    
    db.add(new_account)
    db.commit()
    db.refresh(new_account)
    return new_account


@account_router.get("/me", response_model=AccountRead)
def read_current_account(
    current_account: CurrentAccountDep,
) -> Account:
    return current_account


@account_router.get("", response_model=PaginatedAccounts)
def get_accounts(
    db: SessionDep,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
) -> PaginatedAccounts:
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
    db: SessionDep,
) -> AccountRead:
    account = db.get(Account, account_id)

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Account not found",
        )
    return account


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
    data: AccountDelete, 
    request : Request
) -> None:

    if current_account.id != account_id:
        if current_account.role is None or current_account.role.name != "ADMIN":
            raise HTTPException(
                status_code=403,
                detail="You cannot delete another account",
            )
        
    if not verify_password(data.password, current_account.password_hash):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Incorrect password",
        )
         
    session_location = SessionLocation(
        status=LocationStatus.deleted
    ) 

    client_ip = request.client.host
    set_location(
            client_ip,
            db,
            session_location 
        )
    
    db.delete(current_account)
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
