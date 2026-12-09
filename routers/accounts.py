from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.account import (
    AccountCreate,
    AccountUpdate,
    AccountResponse
)

from services import account_service


router = APIRouter(
    prefix="/accounts",
    tags=["Accounts"]
)


@router.post(
    "/",
    response_model=AccountResponse,
    status_code=201
)
def create_account(
    data: AccountCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return account_service.create_account(
        db,
        current_user.id,
        data
    )


@router.get("/", response_model=list[AccountResponse])
def get_accounts(
    include_archived: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return account_service.get_accounts(
        db,
        current_user.id,
        include_archived
    )


@router.get("/summary")
def get_account_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return account_service.get_account_summary(
        db,
        current_user.id
    )


@router.get(
    "/{account_id}",
    response_model=AccountResponse
)
def get_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return account_service.get_account(
        db,
        current_user.id,
        account_id
    )


@router.patch(
    "/{account_id}",
    response_model=AccountResponse
)
def update_account(
    account_id: int,
    data: AccountUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return account_service.update_account(
        db,
        current_user.id,
        account_id,
        data
    )


@router.delete("/{account_id}")
def delete_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return account_service.delete_account(
        db,
        current_user.id,
        account_id
    )