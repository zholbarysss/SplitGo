from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.savings_goal import (
    SavingsGoalCreate,
    SavingsGoalUpdate,
    SavingsGoalResponse,
    SavingsContributionCreate,
    SavingsContributionResponse
)

from services import savings_service


router = APIRouter(
    prefix="/savings",
    tags=["Savings Goals"]
)


@router.post(
    "/",
    response_model=SavingsGoalResponse,
    status_code=201
)
def create_goal(
    data: SavingsGoalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return savings_service.create_goal(
        db,
        current_user.id,
        data
    )


@router.get(
    "/",
    response_model=list[SavingsGoalResponse]
)
def get_goals(
    include_archived: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return savings_service.get_goals(
        db,
        current_user.id,
        include_archived
    )


@router.get(
    "/{goal_id}",
    response_model=SavingsGoalResponse
)
def get_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return savings_service.get_goal_details(
        db,
        current_user.id,
        goal_id
    )


@router.patch(
    "/{goal_id}",
    response_model=SavingsGoalResponse
)
def update_goal(
    goal_id: int,
    data: SavingsGoalUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return savings_service.update_goal(
        db,
        current_user.id,
        goal_id,
        data
    )


@router.delete("/{goal_id}")
def delete_goal(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return savings_service.delete_goal(
        db,
        current_user.id,
        goal_id
    )


@router.post(
    "/{goal_id}/contributions",
    response_model=SavingsContributionResponse,
    status_code=201
)
def create_contribution(
    goal_id: int,
    data: SavingsContributionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return savings_service.create_contribution(
        db,
        current_user.id,
        goal_id,
        data
    )


@router.get(
    "/{goal_id}/contributions",
    response_model=list[SavingsContributionResponse]
)
def get_contributions(
    goal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return savings_service.get_contributions(
        db,
        current_user.id,
        goal_id
    )


@router.delete(
    "/{goal_id}/contributions/{contribution_id}"
)
def delete_contribution(
    goal_id: int,
    contribution_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return savings_service.delete_contribution(
        db,
        current_user.id,
        goal_id,
        contribution_id
    )
from pydantic import BaseModel, Field
from decimal import Decimal
from typing import Literal

class SavingsOperation(BaseModel):
    type: Literal['deposit','withdrawal','spend']
    amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)
    account_id: int | None = None
    category_id: int | None = None
    note: str | None = Field(default=None, max_length=200)

@router.post('/{goal_id}/operations')
def operate(goal_id: int, data: SavingsOperation, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return savings_service.operate(db, current_user.id, goal_id, data)
