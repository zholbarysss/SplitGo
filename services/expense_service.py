from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from models.expense import Expense
from services.group_service import get_group


def expense_to_dict(expense):
    return {
        "id": expense.id,
        "group_id": expense.group_id,
        "title": expense.title,
        "amount": expense.amount,
        "paid_by": expense.paid_by
    }


def create_expense(data, db: Session):
    group = get_group(data.group_id, db)

    if data.paid_by not in group["members"]:
        raise HTTPException(
            status_code=400,
            detail="Payer must be a group member"
        )

    if data.amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Amount must be greater than zero"
        )

    expense = Expense(
        group_id=data.group_id,
        title=data.title,
        amount=data.amount,
        paid_by=data.paid_by
    )

    db.add(expense)
    db.commit()
    db.refresh(expense)

    return expense_to_dict(expense)


def get_expenses(db: Session, group_id=None):
    statement = select(Expense)

    if group_id is not None:
        get_group(group_id, db)
        statement = statement.where(Expense.group_id == group_id)

    expenses = db.scalars(statement).all()

    return [expense_to_dict(expense) for expense in expenses]


def get_expense(expense_id: int, db: Session):
    expense = db.get(Expense, expense_id)

    if expense is None:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    return expense_to_dict(expense)


def delete_expense(expense_id: int, db: Session):
    expense = db.get(Expense, expense_id)

    if expense is None:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    db.delete(expense)
    db.commit()

    return {"message": "Expense deleted successfully"}


def update_expense(expense_id: int, data, db: Session):
    expense = db.get(Expense, expense_id)

    if expense is None:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    updates = data.model_dump(exclude_unset=True)

    if "paid_by" in updates:
        group = get_group(expense.group_id, db)

        if updates["paid_by"] not in group["members"]:
            raise HTTPException(
                status_code=400,
                detail="Payer must be a group member"
            )

    if "amount" in updates and updates["amount"] <= 0:
        raise HTTPException(
            status_code=400,
            detail="Amount must be greater than zero"
        )

    for key, value in updates.items():
        setattr(expense, key, value)

    db.commit()
    db.refresh(expense)

    return expense_to_dict(expense)