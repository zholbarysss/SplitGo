from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.investment import (
    InvestmentCreate,
    InvestmentUpdate,
    InvestmentResponse,
    InvestmentTransactionCreate,
    InvestmentTransactionResponse
)

from services import investment_service


router = APIRouter(
    prefix="/investments",
    tags=["Investments"]
)


@router.post(
    "/",
    response_model=InvestmentResponse,
    status_code=201
)
def create(
    data: InvestmentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return investment_service.create_investment(
        db, user.id, data
    )


@router.get("/", response_model=list[InvestmentResponse])
def get_all(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return investment_service.get_investments(
        db, user.id
    )


@router.get(
    "/{investment_id}",
    response_model=InvestmentResponse
)
def get_one(
    investment_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return investment_service.get_details(
        db, user.id, investment_id
    )


@router.patch(
    "/{investment_id}",
    response_model=InvestmentResponse
)
def update(
    investment_id: int,
    data: InvestmentUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return investment_service.update_investment(
        db, user.id, investment_id, data
    )


@router.delete("/{investment_id}")
def delete(
    investment_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return investment_service.delete_investment(
        db, user.id, investment_id
    )


@router.post(
    "/{investment_id}/transactions",
    response_model=InvestmentTransactionResponse,
    status_code=201
)
def create_transaction(
    investment_id: int,
    data: InvestmentTransactionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return investment_service.create_transaction(
        db, user.id, investment_id, data
    )


@router.get(
    "/{investment_id}/transactions",
    response_model=list[InvestmentTransactionResponse]
)
def get_transactions(
    investment_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return investment_service.get_transactions(
        db, user.id, investment_id
    )


@router.delete(
    "/{investment_id}/transactions/{transaction_id}"
)
def delete_transaction(
    investment_id: int,
    transaction_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return investment_service.delete_transaction(
        db, user.id, investment_id, transaction_id
    )