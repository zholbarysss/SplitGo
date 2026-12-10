from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.smart_split import (
    SmartExpenseCreate,
    SmartExpenseResponse,
    SplitPreviewRequest,
    SplitPreviewResponse
)

from services import smart_split_service


router = APIRouter(
    prefix="/smart-split",
    tags=["Smart Split"]
)


@router.post(
    "/preview",
    response_model=SplitPreviewResponse
)
def preview_split(
    data: SplitPreviewRequest,
    current_user: User = Depends(get_current_user)
):
    return smart_split_service.preview(data)


@router.post(
    "/expenses",
    response_model=SmartExpenseResponse,
    status_code=201
)
def create_expense(
    data: SmartExpenseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return smart_split_service.create_expense(
        db, current_user.id, data
    )


@router.get(
    "/expenses/{expense_id}",
    response_model=SmartExpenseResponse
)
def get_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return smart_split_service.get_expense(
        db, current_user.id, expense_id
    )


@router.get(
    "/groups/{group_id}/expenses",
    response_model=list[SmartExpenseResponse]
)
def get_group_expenses(
    group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return smart_split_service.get_group_expenses(
        db, current_user.id, group_id
    )