from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException

from sqlalchemy import select, func, case
from sqlalchemy.orm import Session

from models.savings_goal import SavingsGoal
from models.account import Account
from models.transaction import Transaction
from schemas.transaction import TransactionCreate
from services.transaction_service import create_transaction
from models.savings_contribution import SavingsContribution

from schemas.savings_goal import (
    SavingsGoalCreate,
    SavingsGoalUpdate,
    SavingsContributionCreate
)


MAX_AMOUNT = Decimal("9999999999999999.99")


def get_goal(
    db: Session,
    user_id: int,
    goal_id: int,
    lock: bool = False
):

    statement = select(SavingsGoal).where(
        SavingsGoal.id == goal_id,
        SavingsGoal.user_id == user_id
    )

    if lock:
        statement = statement.with_for_update()

    goal = db.scalar(statement)

    if goal is None:

        raise HTTPException(
            status_code=404,
            detail="Savings goal not found"
        )

    return goal


def calculate_saved(
    db: Session,
    goal_id: int
):

    goal = db.get(SavingsGoal, goal_id)
    if goal.account_id is not None:
        return db.get(Account, goal.account_id).balance
    statement = select(
        func.coalesce(
            func.sum(
                case(
                    (
                        SavingsContribution.type == "deposit",
                        SavingsContribution.amount
                    ),
                    else_=-SavingsContribution.amount
                )
            ),
            0
        )
    ).where(
        SavingsContribution.goal_id == goal_id
    )

    return Decimal(db.scalar(statement))


def update_goal_status(
    goal: SavingsGoal,
    saved: Decimal
):

    if goal.status == "archived":
        return

    if saved >= goal.target_amount:
        goal.status = "completed"

    else:
        goal.status = "active"


def goal_to_dict(
    db: Session,
    goal: SavingsGoal
):

    saved = calculate_saved(
        db, goal.id
    )

    update_goal_status(goal, saved)
    remaining = max(
        goal.target_amount - saved,
        Decimal("0.00")
    )

    progress = round(
        float(saved / goal.target_amount * 100),
        2
    )

    days_remaining = None

    if goal.deadline is not None:

        today = datetime.now(timezone.utc).date()

        days_remaining = (
            goal.deadline - today
        ).days

    return {
        "id": goal.id,
        "account_id": goal.account_id,
        "user_id": goal.user_id,
        "name": goal.name,
        "description": goal.description,
        "target_amount": goal.target_amount,
        "saved_amount": saved,
        "remaining_amount": remaining,
        "currency": goal.currency,
        "deadline": goal.deadline,
        "color": goal.color,
        "icon": goal.icon,
        "status": goal.status,
        "progress": progress,
        "days_remaining": days_remaining,
        "created_at": goal.created_at
    }


def create_goal(
    db: Session,
    user_id: int,
    data: SavingsGoalCreate
):

    goal = SavingsGoal(
        user_id=user_id,
        **data.model_dump()
    )

    account = Account(user_id=user_id, name=data.name, bank="other", account_type="deposit", currency=data.currency, initial_balance=Decimal(0), balance=Decimal(0), color=data.color, icon=data.icon)
    db.add(account)
    db.flush()
    goal.account_id = account.id
    db.add(goal)
    db.commit()
    db.refresh(goal)

    return goal_to_dict(db, goal)


def get_goals(
    db: Session,
    user_id: int,
    include_archived: bool = False
):

    statement = select(SavingsGoal).where(
        SavingsGoal.user_id == user_id
    )

    if not include_archived:

        statement = statement.where(
            SavingsGoal.status != "archived"
        )

    statement = statement.order_by(
        SavingsGoal.created_at.desc()
    )

    goals = db.scalars(statement).all()

    return [
        goal_to_dict(db, goal)
        for goal in goals
    ]


def get_goal_details(
    db: Session,
    user_id: int,
    goal_id: int
):

    goal = get_goal(
        db, user_id, goal_id
    )

    return goal_to_dict(db, goal)


def update_goal(
    db: Session,
    user_id: int,
    goal_id: int,
    data: SavingsGoalUpdate
):

    goal = get_goal(
        db, user_id, goal_id, lock=True
    )

    changes = data.model_dump(
        exclude_unset=True
    )

    is_archived = changes.pop(
        "is_archived", None
    )

    for key, value in changes.items():

        setattr(goal, key, value)

    if is_archived is True:
        goal.status = "archived"

    elif is_archived is False:
        goal.status = "active"

    saved = calculate_saved(
        db, goal.id
    )

    update_goal_status(goal, saved)

    db.commit()
    db.refresh(goal)

    return goal_to_dict(db, goal)


def delete_goal(
    db: Session,
    user_id: int,
    goal_id: int
):

    goal = get_goal(
        db, user_id, goal_id, lock=True
    )

    contribution_id = db.scalar(
        select(SavingsContribution.id)
        .where(
            SavingsContribution.goal_id == goal.id
        )
        .limit(1)
    )

    if contribution_id is not None:

        goal.status = "archived"

        db.commit()

        return {
            "message": "Savings goal archived successfully",
            "archived": True
        }

    if goal.account_id is not None:
        goal.status = "archived"
        db.commit()
        return {"archived": True}
    db.delete(goal)
    db.commit()

    return {
        "message": "Savings goal deleted successfully",
        "archived": False
    }


def create_contribution(*args, **kwargs):
    raise HTTPException(400, "Use savings operations instead")

def delete_contribution(*args, **kwargs):
    raise HTTPException(400, "Legacy history is read-only")

def get_contributions(db, user_id, goal_id):
    goal = get_goal(db, user_id, goal_id)
    return list(db.scalars(select(SavingsContribution).where(SavingsContribution.goal_id == goal.id)).all())

def operate(db, user_id, goal_id, data):
    goal = get_goal(db, user_id, goal_id, lock=True)
    if goal.status == "archived" or goal.account_id is None:
        raise HTTPException(400, "Goal is archived or legacy")
    other = data.account_id
    if data.type != "spend":
        account = db.scalar(select(Account).where(Account.id == other, Account.user_id == user_id))
        if account is None or account.currency != goal.currency or other == goal.account_id:
            raise HTTPException(400, "Choose another account in the same currency")
    source = other if data.type == "deposit" else goal.account_id
    dest = goal.account_id if data.type == "deposit" else other
    return create_transaction(db, user_id, TransactionCreate(account_id=source, destination_account_id=dest if data.type != "spend" else None, destination_amount=data.amount if data.type != "spend" else None, type="expense" if data.type == "spend" else "transfer", amount=data.amount, title=data.note or goal.name, category_id=data.category_id if data.type == "spend" else None))
