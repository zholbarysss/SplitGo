from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select

from models.expense import Expense
from models.expense_split import ExpenseSplit
from models.settlement import Settlement

from services.smart_split_service import (
    get_owned_group,
    get_members,
    allocate_amount
)


ZERO = Decimal("0")


def calculate_balances(db, group_id):

    members = get_members(db, group_id)

    names = {
        member.id: member.name
        for member in members
    }

    if len(set(names.values())) != len(names):

        raise HTTPException(
            409, "Group member names must be unique"
        )

    name_to_id = {
        name: member_id
        for member_id, name in names.items()
    }

    balances = {
        member.id: ZERO
        for member in members
    }

    expenses = db.scalars(
        select(Expense).where(
            Expense.group_id == group_id
        )
    ).all()

    for expense in expenses:

        amount = Decimal(str(expense.amount))

        payer_id = name_to_id.get(expense.paid_by)

        if payer_id is None:

            raise HTTPException(409, "Invalid expense payer")

        balances[payer_id] += amount

        splits = db.scalars(
            select(ExpenseSplit).where(
                ExpenseSplit.expense_id == expense.id
            )
        ).all()

        if splits:

            if sum(
                (split.amount for split in splits), ZERO
            ) != amount:

                raise HTTPException(
                    409, "Expense split amount mismatch"
                )

            for split in splits:

                if split.member_id not in balances:

                    raise HTTPException(
                        409, "Invalid split member"
                    )

                balances[split.member_id] -= split.amount

        else:

            weights = {
                member.id: Decimal("1")
                for member in members
            }

            shares = allocate_amount(amount, weights)

            for member_id, share in shares.items():

                balances[member_id] -= share

    settlements = db.scalars(
        select(Settlement).where(
            Settlement.group_id == group_id
        )
    ).all()

    for settlement in settlements:

        if (
            settlement.from_member_id not in balances
            or settlement.to_member_id not in balances
        ):

            raise HTTPException(409, "Invalid settlement member")

        balances[settlement.from_member_id] += settlement.amount

        balances[settlement.to_member_id] -= settlement.amount

    return names, balances


def get_plan(db, user_id, group_id):

    group = get_owned_group(db, user_id, group_id)

    names, balances = calculate_balances(db, group.id)

    debtors = [
        [member_id, -balance]
        for member_id, balance in balances.items()
        if balance < 0
    ]

    creditors = [
        [member_id, balance]
        for member_id, balance in balances.items()
        if balance > 0
    ]

    total_debt = sum(
        (item[1] for item in debtors), ZERO
    )

    payments = []

    while debtors and creditors:

        debtors.sort(key=lambda item: item[1], reverse=True)
        creditors.sort(key=lambda item: item[1], reverse=True)

        debtor = debtors[0]
        creditor = creditors[0]

        amount = min(debtor[1], creditor[1])

        payments.append({
            "from_member_id": debtor[0],
            "from_member_name": names[debtor[0]],
            "to_member_id": creditor[0],
            "to_member_name": names[creditor[0]],
            "amount": amount
        })

        debtor[1] -= amount
        creditor[1] -= amount

        if debtor[1] == 0:
            debtors.pop(0)

        if creditor[1] == 0:
            creditors.pop(0)

    return {
        "group_id": group.id,
        "balances": [
            {
                "member_id": member_id,
                "member_name": names[member_id],
                "balance": balance
            }
            for member_id, balance in balances.items()
        ],
        "suggested_payments": payments,
        "total_debt": total_debt,
        "payment_count": len(payments),
        "is_settled": total_debt == 0
    }


def settlement_to_dict(settlement, names):

    return {
        "id": settlement.id,
        "group_id": settlement.group_id,
        "from_member_id": settlement.from_member_id,
        "from_member_name": names[settlement.from_member_id],
        "to_member_id": settlement.to_member_id,
        "to_member_name": names[settlement.to_member_id],
        "amount": settlement.amount,
        "note": settlement.note,
        "settlement_date": settlement.settlement_date,
        "created_at": settlement.created_at
    }


def create_settlement(db, user_id, data):

    group = get_owned_group(
        db, user_id, data.group_id, lock=True
    )

    names, balances = calculate_balances(db, group.id)

    if (
        data.from_member_id not in balances
        or data.to_member_id not in balances
    ):

        raise HTTPException(400, "Invalid group members")

    sender = balances[data.from_member_id]
    receiver = balances[data.to_member_id]

    if sender >= 0 or receiver <= 0:

        raise HTTPException(400, "Invalid settlement direction")

    if data.amount > min(-sender, receiver):

        raise HTTPException(
            400, "Settlement exceeds outstanding balance"
        )

    settlement = Settlement(**data.model_dump())

    db.add(settlement)
    db.commit()
    db.refresh(settlement)

    return settlement_to_dict(settlement, names)


def get_settlements(db, user_id, group_id):

    group = get_owned_group(db, user_id, group_id)

    names = {
        member.id: member.name
        for member in get_members(db, group.id)
    }

    settlements = db.scalars(
        select(Settlement).where(
            Settlement.group_id == group.id
        ).order_by(Settlement.settlement_date.desc())
    ).all()

    return [
        settlement_to_dict(settlement, names)
        for settlement in settlements
    ]


def delete_settlement(db, user_id, group_id, settlement_id):

    group = get_owned_group(
        db, user_id, group_id, lock=True
    )

    settlement = db.scalar(
        select(Settlement).where(
            Settlement.id == settlement_id,
            Settlement.group_id == group.id
        )
    )

    if settlement is None:

        raise HTTPException(404, "Settlement not found")

    db.delete(settlement)
    db.commit()

    return {"message": "Settlement deleted"}