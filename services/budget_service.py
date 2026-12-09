from datetime import datetime, time, timezone
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from models.budget import Budget
from models.transaction import Transaction
from models.category import Category

from schemas.budget import BudgetCreate, BudgetUpdate
from services.category_service import get_category


def get_budget(
    db: Session,
    user_id: int,
    budget_id: int,
    lock: bool = False
):

    statement = select(Budget).where(
        Budget.id == budget_id,
        Budget.user_id == user_id
    )

    if lock:
        statement = statement.with_for_update()

    budget = db.scalar(statement)

    if budget is None:
        raise HTTPException(
            status_code=404,
            detail="Budget not found"
        )

    return budget


def validate_category(
    db: Session,
    user_id: int,
    category_id: int | None
):

    if category_id is None:
        return

    category = get_category(
        db, user_id, category_id, lock=True
    )

    if category.type != "expense":
        raise HTTPException(
            status_code=400,
            detail="Budget requires an expense category"
        )


def calculate_spent(
    db: Session,
    budget: Budget
):

    start = datetime.combine(
        budget.start_date,
        time.min,
        tzinfo=timezone.utc
    )

    end = datetime.combine(
        budget.end_date,
        time.max,
        tzinfo=timezone.utc
    )

    statement = select(
        func.coalesce(
            func.sum(Transaction.amount),
            0
        )
    ).where(
        Transaction.user_id == budget.user_id,
        Transaction.type == "expense",
        Transaction.currency == budget.currency,
        Transaction.transaction_date >= start,
        Transaction.transaction_date <= end
    )

    if budget.category_id is not None:

        statement = statement.where(
            Transaction.category_id == budget.category_id
        )

    return Decimal(db.scalar(statement))


def budget_to_dict(
    db: Session,
    budget: Budget
):

    spent = calculate_spent(db, budget)

    remaining = budget.amount - spent

    progress = round(
        float(spent / budget.amount * 100),
        2
    )

    category_name = None

    if budget.category_id is not None:

        category = db.scalar(
            select(Category).where(
                Category.id == budget.category_id,
                Category.user_id == budget.user_id
            )
        )

        if category is not None:
            category_name = category.name

    return {
        "id": budget.id,
        "user_id": budget.user_id,
        "name": budget.name,
        "category_id": budget.category_id,
        "category_name": category_name,
        "amount": budget.amount,
        "currency": budget.currency,
        "period": budget.period,
        "start_date": budget.start_date,
        "end_date": budget.end_date,
        "color": budget.color,
        "icon": budget.icon,
        "is_active": budget.is_active,
        "spent_amount": spent,
        "remaining_amount": remaining,
        "progress": progress,
        "is_exceeded": spent > budget.amount,
        "created_at": budget.created_at
    }


def create_budget(
    db: Session,
    user_id: int,
    data: BudgetCreate
):

    validate_category(
        db,
        user_id,
        data.category_id
    )

    budget = Budget(
        user_id=user_id,
        **data.model_dump()
    )

    db.add(budget)
    db.commit()
    db.refresh(budget)

    return budget_to_dict(db, budget)


def get_budgets(
    db: Session,
    user_id: int,
    include_inactive: bool = False
):

    statement = select(Budget).where(
        Budget.user_id == user_id
    )

    if not include_inactive:

        statement = statement.where(
            Budget.is_active.is_(True)
        )

    statement = statement.order_by(
        Budget.created_at.desc()
    )

    budgets = db.scalars(statement).all()

    return [
        budget_to_dict(db, budget)
        for budget in budgets
    ]


def get_budget_details(
    db: Session,
    user_id: int,
    budget_id: int
):

    budget = get_budget(
        db, user_id, budget_id
    )

    return budget_to_dict(db, budget)


def update_budget(
    db: Session,
    user_id: int,
    budget_id: int,
    data: BudgetUpdate
):

    budget = get_budget(
        db, user_id, budget_id, lock=True
    )

    validate_category(
        db,
        user_id,
        data.category_id
    )

    for key, value in data.model_dump().items():

        setattr(budget, key, value)

    db.commit()
    db.refresh(budget)

    return budget_to_dict(db, budget)


def delete_budget(
    db: Session,
    user_id: int,
    budget_id: int
):

    budget = get_budget(
        db, user_id, budget_id, lock=True
    )

    db.delete(budget)
    db.commit()

    return {
        "message": "Budget deleted successfully"
    }