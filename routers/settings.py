from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models.user import User

from schemas.user_settings import (
    UserSettingsUpdate,
    UserSettingsResponse
)

from services import settings_service


router = APIRouter(
    prefix="/settings",
    tags=["Settings"]
)


@router.get("/", response_model=UserSettingsResponse)
def get_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return settings_service.get_settings(
        db,
        current_user.id
    )


@router.put("/", response_model=UserSettingsResponse)
def update_settings(
    data: UserSettingsUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return settings_service.update_settings(
        db,
        current_user.id,
        data
    )
from pydantic import BaseModel
from typing import Literal
from fastapi import HTTPException
from sqlalchemy import delete, update, select
from security import verify_password
from models.account import Account
from models.transaction import Transaction
from models.savings_goal import SavingsGoal
from models.savings_contribution import SavingsContribution
from models.budget import Budget
from models.category import Category
from models.debt import Debt
from models.investment import Investment
from models.subscription import Subscription

class ResetRequest(BaseModel):
    password: str
    mode: Literal['history','all']
    confirmation: Literal['RESET']

@router.post('/reset')
def reset(data: ResetRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not verify_password(data.password, current_user.hashed_password):
        raise HTTPException(400, 'Incorrect password')
    uid = current_user.id
    try:
        db.scalars(select(Account).where(Account.user_id == uid).order_by(Account.id).with_for_update()).all()
        db.execute(delete(Transaction).where(Transaction.user_id == uid))
        db.execute(delete(SavingsContribution).where(SavingsContribution.goal_id.in_(select(SavingsGoal.id).where(SavingsGoal.user_id == uid))))
        if data.mode == 'all':
            for model in (SavingsGoal, Budget, Debt, Investment, Subscription, Category, Account):
                db.execute(delete(model).where(model.user_id == uid))
        else:
            db.execute(update(Account).where(Account.user_id == uid).values(balance=Account.initial_balance))
            db.execute(update(SavingsGoal).where(SavingsGoal.user_id == uid, SavingsGoal.status != 'archived').values(status='active'))
        db.commit()
    except Exception:
        db.rollback()
        raise
    return {'message':'Reset completed'}
