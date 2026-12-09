from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from models.debt import Debt
from models.debt_payment import DebtPayment

from schemas.debt import (
    DebtCreate,
    DebtUpdate,
    DebtPaymentCreate
)


def get_debt(db, user_id, debt_id, lock=False):

    statement = select(Debt).where(
        Debt.id == debt_id,
        Debt.user_id == user_id
    )

    if lock:
        statement = statement.with_for_update()

    debt = db.scalar(statement)

    if debt is None:
        raise HTTPException(404, "Debt not found")

    return debt


def calculate_paid(db, debt_id):

    statement = select(
        func.coalesce(func.sum(DebtPayment.amount), 0)
    ).where(
        DebtPayment.debt_id == debt_id
    )

    return Decimal(db.scalar(statement))


def update_status(debt, paid):

    if debt.status == "archived":
        return

    debt.status = (
        "paid" if paid >= debt.amount else "active"
    )


def debt_to_dict(db, debt):

    paid = calculate_paid(db, debt.id)

    remaining = debt.amount - paid

    today = datetime.now(timezone.utc).date()

    return {
        "id": debt.id,
        "user_id": debt.user_id,
        "name": debt.name,
        "person": debt.person,
        "type": debt.type,
        "amount": debt.amount,
        "currency": debt.currency,
        "interest_rate": debt.interest_rate,
        "due_date": debt.due_date,
        "note": debt.note,
        "status": debt.status,
        "paid_amount": paid,
        "remaining_amount": remaining,
        "progress": round(
            float(paid / debt.amount * 100), 2
        ),
        "is_overdue": (
            debt.due_date is not None
            and debt.due_date < today
            and remaining > 0
            and debt.status != "archived"
        ),
        "created_at": debt.created_at
    }


def create_debt(db, user_id, data: DebtCreate):

    debt = Debt(
        user_id=user_id,
        **data.model_dump()
    )

    db.add(debt)
    db.commit()
    db.refresh(debt)

    return debt_to_dict(db, debt)


def get_debts(db, user_id, include_archived=False):

    statement = select(Debt).where(
        Debt.user_id == user_id
    )

    if not include_archived:
        statement = statement.where(
            Debt.status != "archived"
        )

    statement = statement.order_by(
        Debt.created_at.desc()
    )

    return [
        debt_to_dict(db, debt)
        for debt in db.scalars(statement).all()
    ]


def get_details(db, user_id, debt_id):

    return debt_to_dict(
        db, get_debt(db, user_id, debt_id)
    )


def update_debt(db, user_id, debt_id, data: DebtUpdate):

    debt = get_debt(db, user_id, debt_id, lock=True)

    changes = data.model_dump(exclude_unset=True)

    archived = changes.pop("is_archived", None)

    for key, value in changes.items():
        setattr(debt, key, value)

    if archived is True:
        debt.status = "archived"

    elif archived is False:
        debt.status = "active"

    update_status(
        debt, calculate_paid(db, debt.id)
    )

    db.commit()
    db.refresh(debt)

    return debt_to_dict(db, debt)


def create_payment(
    db, user_id, debt_id, data: DebtPaymentCreate
):

    try:

        debt = get_debt(
            db, user_id, debt_id, lock=True
        )

        if debt.status == "archived":
            raise HTTPException(400, "Debt is archived")

        paid = calculate_paid(db, debt.id)

        if paid + data.amount > debt.amount:
            raise HTTPException(
                400, "Payment exceeds remaining debt"
            )

        payment = DebtPayment(
            debt_id=debt.id,
            **data.model_dump()
        )

        db.add(payment)

        update_status(debt, paid + data.amount)

        db.commit()
        db.refresh(payment)

        return payment

    except Exception:
        db.rollback()
        raise


def get_payments(db, user_id, debt_id):

    debt = get_debt(db, user_id, debt_id)

    statement = select(DebtPayment).where(
        DebtPayment.debt_id == debt.id
    ).order_by(
        DebtPayment.payment_date.desc(),
        DebtPayment.id.desc()
    )

    return list(db.scalars(statement).all())


def delete_payment(db, user_id, debt_id, payment_id):

    debt = get_debt(db, user_id, debt_id, lock=True)

    if debt.status == "archived":
        raise HTTPException(400, "Debt is archived")

    payment = db.scalar(
        select(DebtPayment).where(
            DebtPayment.id == payment_id,
            DebtPayment.debt_id == debt.id
        )
    )

    if payment is None:
        raise HTTPException(404, "Payment not found")

    paid = calculate_paid(db, debt.id)

    update_status(debt, paid - payment.amount)

    db.delete(payment)
    db.commit()

    return {"message": "Payment deleted"}


def delete_debt(db, user_id, debt_id):

    debt = get_debt(db, user_id, debt_id, lock=True)

    payment_id = db.scalar(
        select(DebtPayment.id).where(
            DebtPayment.debt_id == debt.id
        ).limit(1)
    )

    if payment_id is not None:

        debt.status = "archived"
        db.commit()

        return {"message": "Debt archived"}

    db.delete(debt)
    db.commit()

    return {"message": "Debt deleted"}