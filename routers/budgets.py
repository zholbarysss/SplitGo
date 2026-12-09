from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.budget import (
    BudgetCreate,
    BudgetUpdate,
    BudgetResponse
)

from services import budget_service


router = APIRouter(
    prefix="/budgets",
    tags=["Budgets"]
)


@router.post(
    "/",
    response_model=BudgetResponse,
    status_code=201
)
def create_budget(
    data: BudgetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return budget_service.create_budget(
        db,
        current_user.id,
        data
    )


@router.get(
    "/",
    response_model=list[BudgetResponse]
)
def get_budgets(
    include_inactive: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return budget_service.get_budgets(
        db,
        current_user.id,
        include_inactive
    )


@router.get(
    "/{budget_id}",
    response_model=BudgetResponse
)
def get_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return budget_service.get_budget_details(
        db,
        current_user.id,
        budget_id
    )


@router.put(
    "/{budget_id}",
    response_model=BudgetResponse
)
def update_budget(
    budget_id: int,
    data: BudgetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return budget_service.update_budget(
        db,
        current_user.id,
        budget_id,
        data
    )


@router.delete("/{budget_id}")
def delete_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return budget_service.delete_budget(
        db,
        current_user.id,
        budget_id
    )