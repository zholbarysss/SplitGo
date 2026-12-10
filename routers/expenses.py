from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.expense import (
    ExpenseCreate,
    ExpenseUpdate,
    ExpenseResponse
)

from services import expense_service


router = APIRouter(
    prefix="/expenses",
    tags=["Expenses"]
)


@router.post(
    "/",
    response_model=ExpenseResponse,
    status_code=201
)
def create_expense(
    data: ExpenseCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return expense_service.create_expense(
        data, db, user.id
    )


@router.get(
    "/",
    response_model=list[ExpenseResponse]
)
def get_expenses(
    group_id: int | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return expense_service.get_expenses(
        db, user.id, group_id
    )


@router.get(
    "/{expense_id}",
    response_model=ExpenseResponse
)
def get_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return expense_service.get_expense(
        expense_id, db, user.id
    )


@router.patch(
    "/{expense_id}",
    response_model=ExpenseResponse
)
def update_expense(
    expense_id: int,
    data: ExpenseUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return expense_service.update_expense(
        expense_id, data, db, user.id
    )


@router.delete("/{expense_id}")
def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):

    return expense_service.delete_expense(
        expense_id, db, user.id
    )