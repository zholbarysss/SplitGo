from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.debt import (
    DebtCreate,
    DebtUpdate,
    DebtResponse,
    DebtPaymentCreate,
    DebtPaymentResponse
)

from services import debt_service


router = APIRouter(
    prefix="/debts",
    tags=["Debts & Loans"]
)


@router.post("/", response_model=DebtResponse, status_code=201)
def create(
    data: DebtCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return debt_service.create_debt(db, user.id, data)


@router.get("/", response_model=list[DebtResponse])
def get_all(
    include_archived: bool = False,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return debt_service.get_debts(
        db, user.id, include_archived
    )


@router.get("/{debt_id}", response_model=DebtResponse)
def get_one(
    debt_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return debt_service.get_details(
        db, user.id, debt_id
    )


@router.patch("/{debt_id}", response_model=DebtResponse)
def update(
    debt_id: int,
    data: DebtUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return debt_service.update_debt(
        db, user.id, debt_id, data
    )


@router.delete("/{debt_id}")
def delete(
    debt_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return debt_service.delete_debt(
        db, user.id, debt_id
    )


@router.post(
    "/{debt_id}/payments",
    response_model=DebtPaymentResponse,
    status_code=201
)
def create_payment(
    debt_id: int,
    data: DebtPaymentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return debt_service.create_payment(
        db, user.id, debt_id, data
    )


@router.get(
    "/{debt_id}/payments",
    response_model=list[DebtPaymentResponse]
)
def get_payments(
    debt_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return debt_service.get_payments(
        db, user.id, debt_id
    )


@router.delete("/{debt_id}/payments/{payment_id}")
def delete_payment(
    debt_id: int,
    payment_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return debt_service.delete_payment(
        db, user.id, debt_id, payment_id
    )