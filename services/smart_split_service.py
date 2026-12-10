from decimal import Decimal, ROUND_DOWN, localcontext

from fastapi import HTTPException
from sqlalchemy import select

from models.group import Group, GroupMember
from models.expense import Expense
from models.expense_split import ExpenseSplit


ZERO = Decimal("0")
CENT = Decimal("0.01")


def get_owned_group(db, user_id, group_id, lock=False):

    statement = select(Group).where(
        Group.id == group_id,
        Group.owner_id == user_id
    )

    if lock:
        statement = statement.with_for_update()

    group = db.scalar(statement)

    if group is None:
        raise HTTPException(404, "Group not found")

    return group


def get_members(db, group_id):

    return list(
        db.scalars(
            select(GroupMember).where(
                GroupMember.group_id == group_id
            ).order_by(GroupMember.id)
        ).all()
    )


def allocate_amount(amount, weights):

    with localcontext() as context:

        context.prec = 64

        total_weight = sum(weights.values(), ZERO)

        if total_weight <= 0:

            raise HTTPException(400, "Invalid weights")

        raw = {
            key: amount * weight / total_weight
            for key, weight in weights.items()
        }

        result = {
            key: value.quantize(CENT, rounding=ROUND_DOWN)
            for key, value in raw.items()
        }

        remaining = int(
            (amount - sum(result.values(), ZERO)) / CENT
        )

        ordered = sorted(
            raw,
            key=lambda key: (
                -(raw[key] - result[key]), key
            )
        )

        for key in ordered[:remaining]:

            result[key] += CENT

        return result


def calculate_splits(amount, split_type, members):

    weights = {
        member.member_id: member.value
        for member in members
    }

    if split_type == "exact":

        if sum(weights.values(), ZERO) != amount:

            raise HTTPException(
                400, "Exact amounts must equal expense amount"
            )

        return weights

    if split_type == "equal":

        weights = {
            member.member_id: Decimal("1")
            for member in members
        }

    return allocate_amount(amount, weights)


def preview(data):

    splits = calculate_splits(
        data.amount,
        data.split_type,
        data.members
    )

    return {
        "amount": data.amount,
        "split_type": data.split_type,
        "splits": [
            {
                "member_id": member_id,
                "amount": amount
            }
            for member_id, amount in splits.items()
        ]
    }


def expense_to_dict(db, expense):

    statement = select(
        ExpenseSplit, GroupMember
    ).join(
        GroupMember,
        GroupMember.id == ExpenseSplit.member_id
    ).where(
        ExpenseSplit.expense_id == expense.id
    )

    rows = db.execute(statement).all()

    return {
        "id": expense.id,
        "group_id": expense.group_id,
        "title": expense.title,
        "amount": expense.amount,
        "paid_by": expense.paid_by,
        "splits": [
            {
                "id": split.id,
                "expense_id": split.expense_id,
                "member_id": member.id,
                "member_name": member.name,
                "split_type": split.split_type,
                "value": split.value,
                "amount": split.amount
            }
            for split, member in rows
        ]
    }


def create_expense(db, user_id, data):

    try:

        group = get_owned_group(
            db, user_id, data.group_id, lock=True
        )

        members = {
            member.id: member
            for member in get_members(db, group.id)
        }

        if data.paid_by_member_id not in members:

            raise HTTPException(400, "Invalid payer")

        payer = members[data.paid_by_member_id]

        if sum(
            member.name == payer.name
            for member in members.values()
        ) != 1:

            raise HTTPException(
                400, "Payer name must be unique"
            )

        for member in data.members:

            if member.member_id not in members:

                raise HTTPException(
                    400, "Member does not belong to group"
                )

        amounts = calculate_splits(
            data.amount,
            data.split_type,
            data.members
        )

        expense = Expense(
            group_id=group.id,
            title=data.title,
            amount=data.amount,
            paid_by=payer.name
        )

        db.add(expense)
        db.flush()

        for member in data.members:

            split = ExpenseSplit(
                expense_id=expense.id,
                member_id=member.member_id,
                split_type=data.split_type,
                value=(
                    Decimal("1")
                    if data.split_type == "equal"
                    else member.value
                ),
                amount=amounts[member.member_id]
            )

            db.add(split)

        db.commit()
        db.refresh(expense)

        return expense_to_dict(db, expense)

    except Exception:

        db.rollback()
        raise


def get_expense(db, user_id, expense_id):

    expense = db.scalar(
        select(Expense).join(
            Group, Group.id == Expense.group_id
        ).where(
            Expense.id == expense_id,
            Group.owner_id == user_id
        )
    )

    if expense is None:

        raise HTTPException(404, "Expense not found")

    return expense_to_dict(db, expense)


def get_group_expenses(db, user_id, group_id):

    group = get_owned_group(db, user_id, group_id)

    expenses = db.scalars(
        select(Expense).where(
            Expense.group_id == group.id
        )
    ).all()

    return [
        expense_to_dict(db, expense)
        for expense in expenses
    ]