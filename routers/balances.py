from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from services.balance_service import calculate_balances
from dependencies import get_current_user
from models.user import User


router = APIRouter(
    prefix="/balances",
    tags=["Balances"]
)


@router.get("/{group_id}")
def get_balances(
    group_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return calculate_balances(
        group_id, db, current_user.id
    )