from datetime import datetime

from fastapi import (
    APIRouter,
    Depends,
    Query,
    HTTPException
)

from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.transaction import (
    TransactionCreate,
    TransactionUpdate,
    TransactionResponse,
    TransactionType
)

from services import transaction_service


router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"]
)


@router.post(
    "/",
    response_model=TransactionResponse,
    status_code=201
)
def create_transaction(
    data: TransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return transaction_service.create_transaction(
        db,
        current_user.id,
        data
    )


@router.get(
    "/",
    response_model=list[TransactionResponse]
)
def get_transactions(
    account_id: int | None = Query(default=None, gt=0),
    category_id: int | None = Query(default=None, gt=0),
    transaction_type: TransactionType | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    search: str | None = Query(default=None, max_length=200),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    for value in (date_from, date_to):

        if value is not None and value.utcoffset() is None:

            raise HTTPException(
                status_code=400,
                detail="Date filters must include a timezone"
            )

    if date_from is not None and date_to is not None:

        if date_from > date_to:

            raise HTTPException(
                status_code=400,
                detail="date_from cannot be later than date_to"
            )

    return transaction_service.get_transactions(
        db=db,
        user_id=current_user.id,
        account_id=account_id,
        category_id=category_id,
        transaction_type=transaction_type,
        date_from=date_from,
        date_to=date_to,
        search=search,
        limit=limit,
        offset=offset
    )


@router.get(
    "/{transaction_id}",
    response_model=TransactionResponse
)
def get_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return transaction_service.get_transaction(
        db,
        current_user.id,
        transaction_id
    )


@router.put(
    "/{transaction_id}",
    response_model=TransactionResponse
)
def update_transaction(
    transaction_id: int,
    data: TransactionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return transaction_service.update_transaction(
        db,
        current_user.id,
        transaction_id,
        data
    )


@router.delete("/{transaction_id}")
def delete_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return transaction_service.delete_transaction(
        db,
        current_user.id,
        transaction_id
    )