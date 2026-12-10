from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select

from models.expense import Expense
from models.group import Group
from models.expense_split import ExpenseSplit
from models.settlement import Settlement

from services.group_service import check_group_owner


def expense_to_dict(expense):

    return {
        "id": expense.id,
        "group_id": expense.group_id,
        "title": expense.title,
        "amount": expense.amount,
        "paid_by": expense.paid_by
    }


def lock_group(db, group_id, owner_id):

    check_group_owner(group_id, db, owner_id)

    return db.scalar(
        select(Group).where(
            Group.id == group_id,
            Group.owner_id == owner_id
        ).with_for_update()
    )


def check_expense_owner(expense_id, db, owner_id):

    expense = db.get(Expense, expense_id)

    if expense is None:
        raise HTTPException(404, "Expense not found")

    check_group_owner(
        expense.group_id, db, owner_id
    )

    return expense


def has_custom_splits(db, expense_id):

    return db.scalar(
        select(ExpenseSplit.id).where(
            ExpenseSplit.expense_id == expense_id
        ).limit(1)
    ) is not None


def has_settlements(db, group_id):

    return db.scalar(
        select(Settlement.id).where(
            Settlement.group_id == group_id
        ).limit(1)
    ) is not None


def create_expense(data, db, owner_id):

    group = lock_group(
        db, data.group_id, owner_id
    )

    members = [
        member.name for member in group.members
    ]

    if members.count(data.paid_by) != 1:
        raise HTTPException(
            400, "Payer must be a unique group member"
        )

    if data.amount <= 0:
        raise HTTPException(
            400, "Amount must be positive"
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


def get_expenses(db, owner_id, group_id=None):

    statement = select(Expense).join(
        Group,
        Group.id == Expense.group_id
    ).where(
        Group.owner_id == owner_id
    )

    if group_id is not None:

        check_group_owner(
            group_id, db, owner_id
        )

        statement = statement.where(
            Expense.group_id == group_id
        )

    expenses = db.scalars(
        statement.order_by(Expense.id.desc())
    ).all()

    return [
        expense_to_dict(expense)
        for expense in expenses
    ]


def get_expense(expense_id, db, owner_id):

    expense = check_expense_owner(
        expense_id, db, owner_id
    )

    return expense_to_dict(expense)


def update_expense(expense_id, data, db, owner_id):

    expense = check_expense_owner(
        expense_id, db, owner_id
    )

    group = lock_group(
        db, expense.group_id, owner_id
    )

    db.refresh(expense)

    values = data.model_dump(
        exclude_unset=True
    )

    if "group_id" in values:

        if values["group_id"] != expense.group_id:

            raise HTTPException(
                400, "Cannot change expense group"
            )

        values.pop("group_id")

    financial_change = any(
        field in values
        for field in ("amount", "paid_by")
    )

    if financial_change:

        if has_custom_splits(db, expense.id):

            raise HTTPException(
                409,
                "Cannot change amount or payer of a smart split expense"
            )

        if has_settlements(db, group.id):

            raise HTTPException(
                409,
                "Remove settlements before changing financial details"
            )

    if "paid_by" in values:

        members = [
            member.name for member in group.members
        ]

        if members.count(values["paid_by"]) != 1:

            raise HTTPException(
                400, "Invalid payer"
            )

    if "amount" in values:

        if (
            values["amount"] is None
            or values["amount"] <= 0
        ):

            raise HTTPException(
                400, "Amount must be positive"
            )

    if "title" in values:

        if (
            values["title"] is None
            or not values["title"].strip()
        ):

            raise HTTPException(
                400, "Title cannot be empty"
            )

    for key, value in values.items():

        setattr(expense, key, value)

    db.commit()
    db.refresh(expense)

    return expense_to_dict(expense)


def delete_expense(expense_id, db, owner_id):

    expense = check_expense_owner(
        expense_id, db, owner_id
    )

    group = lock_group(
        db, expense.group_id, owner_id
    )

    if has_settlements(db, group.id):

        raise HTTPException(
            409,
            "Remove settlements before deleting expenses"
        )

    splits = db.scalars(
        select(ExpenseSplit).where(
            ExpenseSplit.expense_id == expense.id
        )
    ).all()

    for split in splits:

        db.delete(split)

    db.flush()

    db.delete(expense)
    db.commit()

    return {
        "message": "Expense deleted"
    }