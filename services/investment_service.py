from decimal import Decimal, localcontext

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.investment import Investment
from models.investment_transaction import InvestmentTransaction

from schemas.investment import (
    InvestmentCreate,
    InvestmentUpdate,
    InvestmentTransactionCreate
)


ZERO = Decimal("0")


def get_investment(db, user_id, investment_id, lock=False):

    statement = select(Investment).where(
        Investment.id == investment_id,
        Investment.user_id == user_id
    )

    if lock:
        statement = statement.with_for_update()

    investment = db.scalar(statement)

    if investment is None:
        raise HTTPException(404, "Investment not found")

    return investment


def load_transactions(db, investment_id):

    statement = select(InvestmentTransaction).where(
        InvestmentTransaction.investment_id == investment_id
    ).order_by(
        InvestmentTransaction.transaction_date,
        InvestmentTransaction.id
    )

    return list(db.scalars(statement).all())


def calculate_portfolio(transactions, current_price):

    with localcontext() as context:

        context.prec = 64

        quantity = ZERO
        cost_basis = ZERO
        total_buy_cost = ZERO
        realized_profit = ZERO

        for transaction in transactions:

            value = transaction.quantity * transaction.price

            if transaction.type == "buy":

                purchase_cost = value + transaction.fee

                quantity += transaction.quantity
                cost_basis += purchase_cost
                total_buy_cost += purchase_cost

            else:

                if transaction.quantity > quantity:

                    raise HTTPException(
                        400,
                        "Sell quantity exceeds available holdings"
                    )

                average_cost = cost_basis / quantity

                sold_cost = (
                    average_cost * transaction.quantity
                )

                proceeds = value - transaction.fee

                realized_profit += proceeds - sold_cost

                quantity -= transaction.quantity
                cost_basis -= sold_cost

                if quantity == ZERO:
                    cost_basis = ZERO

        average_price = (
            cost_basis / quantity
            if quantity > ZERO
            else ZERO
        )

        current_value = quantity * current_price

        unrealized_profit = current_value - cost_basis

        total_profit = realized_profit + unrealized_profit

        roi = (
            total_profit / total_buy_cost * 100
            if total_buy_cost > ZERO
            else ZERO
        )

        return {
            "quantity": quantity,
            "average_buy_price": average_price,
            "invested_amount": cost_basis,
            "current_value": current_value,
            "realized_profit": realized_profit,
            "unrealized_profit": unrealized_profit,
            "total_profit": total_profit,
            "roi": round(float(roi), 2)
        }


def investment_to_dict(db, investment):

    transactions = load_transactions(db, investment.id)

    statistics = calculate_portfolio(
        transactions,
        investment.current_price
    )

    return {
        "id": investment.id,
        "user_id": investment.user_id,
        "name": investment.name,
        "symbol": investment.symbol,
        "asset_type": investment.asset_type,
        "currency": investment.currency,
        "current_price": investment.current_price,
        "annual_rate": investment.annual_rate,
        "created_at": investment.created_at,
        **statistics
    }


def create_investment(db, user_id, data: InvestmentCreate):

    investment = Investment(
        user_id=user_id,
        **data.model_dump()
    )

    db.add(investment)
    db.commit()
    db.refresh(investment)

    return investment_to_dict(db, investment)


def get_investments(db, user_id):

    statement = select(Investment).where(
        Investment.user_id == user_id
    ).order_by(
        Investment.created_at.desc()
    )

    return [
        investment_to_dict(db, investment)
        for investment in db.scalars(statement).all()
    ]


def get_details(db, user_id, investment_id):

    investment = get_investment(
        db, user_id, investment_id
    )

    return investment_to_dict(db, investment)


def update_investment(
    db, user_id, investment_id, data: InvestmentUpdate
):

    investment = get_investment(
        db, user_id, investment_id, lock=True
    )

    for key, value in data.model_dump(
        exclude_unset=True
    ).items():

        setattr(investment, key, value)

    db.commit()
    db.refresh(investment)

    return investment_to_dict(db, investment)


def create_transaction(
    db,
    user_id,
    investment_id,
    data: InvestmentTransactionCreate
):

    try:

        investment = get_investment(
            db, user_id, investment_id, lock=True
        )

        if (
            data.type == "sell"
            and data.fee > data.quantity * data.price
        ):

            raise HTTPException(
                400, "Fee exceeds sale proceeds"
            )

        transaction = InvestmentTransaction(
            investment_id=investment.id,
            **data.model_dump()
        )

        db.add(transaction)
        db.flush()

        transactions = load_transactions(
            db, investment.id
        )

        calculate_portfolio(
            transactions,
            investment.current_price
        )

        db.commit()
        db.refresh(transaction)

        return transaction

    except Exception:

        db.rollback()
        raise


def get_transactions(db, user_id, investment_id):

    investment = get_investment(
        db, user_id, investment_id
    )

    return list(
        reversed(load_transactions(db, investment.id))
    )


def delete_transaction(
    db, user_id, investment_id, transaction_id
):

    try:

        investment = get_investment(
            db, user_id, investment_id, lock=True
        )

        transaction = db.scalar(
            select(InvestmentTransaction).where(
                InvestmentTransaction.id == transaction_id,
                InvestmentTransaction.investment_id == investment.id
            )
        )

        if transaction is None:

            raise HTTPException(
                404, "Transaction not found"
            )

        db.delete(transaction)
        db.flush()

        calculate_portfolio(
            load_transactions(db, investment.id),
            investment.current_price
        )

        db.commit()

        return {"message": "Investment transaction deleted"}

    except Exception:

        db.rollback()
        raise


def delete_investment(db, user_id, investment_id):

    investment = get_investment(
        db, user_id, investment_id, lock=True
    )

    if load_transactions(db, investment.id):

        raise HTTPException(
            409,
            "Investment has transaction history"
        )

    db.delete(investment)
    db.commit()

    return {"message": "Investment deleted"}