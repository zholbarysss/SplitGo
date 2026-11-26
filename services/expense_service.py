from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from models.expense import Expense
from models.group import Group
from services.group_service import get_group, check_group_owner


def expense_to_dict(expense):
    return {
        "id": expense.id,
        "group_id": expense.group_id,
        "title": expense.title,
        "amount": expense.amount,
        "paid_by": expense.paid_by
    }


def create_expense(data, db: Session, owner_id: int):
    group = get_group(data.group_id, db, owner_id)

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


def get_expenses(db: Session, owner_id: int, group_id=None):
    statement = (
        select(Expense)
        .join(Group, Expense.group_id == Group.id)
        .where(Group.owner_id == owner_id)
    )

    if group_id is not None:
        check_group_owner(group_id, db, owner_id)

        statement = statement.where(
            Expense.group_id == group_id
        )

    expenses = db.scalars(statement).all()

    return [expense_to_dict(expense) for expense in expenses]


def check_expense_owner(expense_id: int, db: Session, owner_id: int):
    expense = db.get(Expense, expense_id)

    if expense is None:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    check_group_owner(expense.group_id, db, owner_id)

    return expense


def get_expense(expense_id: int, db: Session, owner_id: int):
    expense = check_expense_owner(
        expense_id, db, owner_id
    )

    return expense_to_dict(expense)


def delete_expense(expense_id: int, db: Session, owner_id: int):
    expense = check_expense_owner(
        expense_id, db, owner_id
    )

    db.delete(expense)
    db.commit()

    return {"message": "Expense deleted successfully"}


def update_expense(expense_id: int, data, db: Session, owner_id: int):
    expense = check_expense_owner(
        expense_id, db, owner_id
    )

    updates = data.model_dump(exclude_unset=True)

    if "group_id" in updates:
        raise HTTPException(
            status_code=400,
            detail="Changing expense group is not allowed"
        )

    if "paid_by" in updates:
        group = get_group(expense.group_id, db, owner_id)

        if updates["paid_by"] not in group["members"]:
            raise HTTPException(
                status_code=400,
                detail="Payer must be a group member"
            )

    if "amount" in updates:
        if updates["amount"] is None or updates["amount"] <= 0:
            raise HTTPException(
                status_code=400,
                detail="Amount must be greater than zero"
            )

    if "title" in updates and updates["title"] is None:
        raise HTTPException(
            status_code=400,
            detail="Title cannot be null"
        )

    for key, value in updates.items():
        setattr(expense, key, value)

    db.commit()
    db.refresh(expense)

    return expense_to_dict(expense)