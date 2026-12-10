from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException

from sqlalchemy import select, or_
from sqlalchemy.orm import Session

from models.account import Account
from models.transaction import Transaction

from schemas.transaction import (
    TransactionCreate,
    TransactionUpdate
)

from services.category_service import get_category


MAX_BALANCE = Decimal("9999999999999999.99")


def get_transaction(
    db: Session,
    user_id: int,
    transaction_id: int,
    lock: bool = False
):

    statement = select(Transaction).where(
        Transaction.id == transaction_id,
        Transaction.user_id == user_id
    )

    if lock:
        statement = statement.with_for_update()

    transaction = db.scalar(statement)

    if transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    return transaction


def lock_accounts(
    db: Session,
    user_id: int,
    account_ids
):

    ids = sorted({
        account_id
        for account_id in account_ids
        if account_id is not None
    })

    accounts = db.scalars(
        select(Account)
        .where(
            Account.user_id == user_id,
            Account.id.in_(ids)
        )
        .order_by(Account.id)
        .with_for_update()
    ).all()

    result = {
        account.id: account
        for account in accounts
    }

    if len(result) != len(ids):
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    return result


def validate_transaction(
    db: Session,
    user_id: int,
    data,
    accounts
):

    account = accounts[data.account_id]

    if not account.is_active:
        raise HTTPException(
            status_code=400,
            detail="Account is archived"
        )

    destination = None
    exchange_rate = None

    if data.category_id is not None:

        category = get_category(
            db,
            user_id,
            data.category_id,
            lock=True
        )

        if category.type != data.type:
            raise HTTPException(
                status_code=400,
                detail="Category type does not match transaction type"
            )

    if data.type == "transfer":

        destination = accounts[
            data.destination_account_id
        ]

        if not destination.is_active:
            raise HTTPException(
                status_code=400,
                detail="Destination account is archived"
            )

        if account.currency == destination.currency:

            if data.amount != data.destination_amount:
                raise HTTPException(
                    status_code=400,
                    detail="Same currency transfers must have equal amounts"
                )

            exchange_rate = Decimal("1")

        else:

            exchange_rate = (
                data.destination_amount / data.amount
            ).quantize(Decimal("0.0000000001"))

            if (
                exchange_rate <= 0
                or exchange_rate >= Decimal("10000000000")
            ):
                raise HTTPException(
                    status_code=400,
                    detail="Exchange rate is outside supported range"
                )

    return account, destination, exchange_rate


def apply_balance_effect(
    transaction,
    accounts,
    reverse: bool = False
):

    account = accounts[transaction.account_id]

    multiplier = (
        Decimal("-1")
        if reverse
        else Decimal("1")
    )

    amount = transaction.amount * multiplier

    if transaction.type == "income":

        account.balance += amount

    elif transaction.type == "expense":

        account.balance -= amount

    elif transaction.type == "transfer":

        destination = accounts[
            transaction.destination_account_id
        ]

        account.balance -= amount

        destination.balance += (
            transaction.destination_amount
            * multiplier
        )


def validate_balances(accounts):

    for account in accounts.values():
        if account.account_type == "deposit" and account.balance < 0:
            raise HTTPException(400, "Insufficient deposit balance")

        if abs(account.balance) > MAX_BALANCE:

            raise HTTPException(
                status_code=400,
                detail="Account balance exceeds supported range"
            )


def create_transaction(
    db: Session,
    user_id: int,
    data: TransactionCreate
):

    try:

        accounts = lock_accounts(
            db,
            user_id,
            [
                data.account_id,
                data.destination_account_id
            ]
        )

        account, destination, exchange_rate = (
            validate_transaction(
                db,
                user_id,
                data,
                accounts
            )
        )

        if data.type == "transfer" and account.balance < data.amount:
            raise HTTPException(400, "Insufficient account balance")
        transaction = Transaction(
            user_id=user_id,
            **data.model_dump(),
            currency=account.currency,
            exchange_rate=exchange_rate
        )

        apply_balance_effect(
            transaction,
            accounts
        )

        validate_balances(accounts)

        db.add(transaction)
        db.commit()
        db.refresh(transaction)

        return transaction

    except Exception:
        db.rollback()
        raise


def get_transactions(
    db: Session,
    user_id: int,
    account_id: int | None = None,
    category_id: int | None = None,
    transaction_type: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    search: str | None = None,
    limit: int = 100,
    offset: int = 0
):

    statement = select(Transaction).where(
        Transaction.user_id == user_id
    )

    if account_id is not None:

        statement = statement.where(
            or_(
                Transaction.account_id == account_id,
                Transaction.destination_account_id == account_id
            )
        )

    if category_id is not None:

        statement = statement.where(
            Transaction.category_id == category_id
        )

    if transaction_type is not None:

        statement = statement.where(
            Transaction.type == transaction_type
        )

    if date_from is not None:

        statement = statement.where(
            Transaction.transaction_date >= date_from
        )

    if date_to is not None:

        statement = statement.where(
            Transaction.transaction_date <= date_to
        )

    if search:

        statement = statement.where(
            or_(
                Transaction.title.ilike(f"%{search}%"),
                Transaction.note.ilike(f"%{search}%")
            )
        )

    statement = (
        statement
        .order_by(
            Transaction.transaction_date.desc(),
            Transaction.id.desc()
        )
        .limit(limit)
        .offset(offset)
    )

    return list(db.scalars(statement).all())


def update_transaction(
    db: Session,
    user_id: int,
    transaction_id: int,
    data: TransactionUpdate
):

    try:

        transaction = get_transaction(
            db,
            user_id,
            transaction_id,
            lock=True
        )

        accounts = lock_accounts(
            db,
            user_id,
            [
                transaction.account_id,
                transaction.destination_account_id,
                data.account_id,
                data.destination_account_id
            ]
        )

        account, destination, exchange_rate = (
            validate_transaction(
                db,
                user_id,
                data,
                accounts
            )
        )

        # Reverse the previous transaction
        apply_balance_effect(
            transaction,
            accounts,
            reverse=True
        )

        # Update transaction fields
        for key, value in data.model_dump().items():

            setattr(transaction, key, value)

        transaction.currency = account.currency
        transaction.exchange_rate = exchange_rate

        # Apply the updated transaction
        apply_balance_effect(
            transaction,
            accounts
        )

        validate_balances(accounts)

        db.commit()
        db.refresh(transaction)

        return transaction

    except Exception:
        db.rollback()
        raise


def delete_transaction(
    db: Session,
    user_id: int,
    transaction_id: int
):

    try:

        transaction = get_transaction(
            db,
            user_id,
            transaction_id,
            lock=True
        )

        accounts = lock_accounts(
            db,
            user_id,
            [
                transaction.account_id,
                transaction.destination_account_id
            ]
        )

        apply_balance_effect(
            transaction,
            accounts,
            reverse=True
        )

        validate_balances(accounts)

        db.delete(transaction)
        db.commit()

        return {
            "message": "Transaction deleted successfully"
        }

    except Exception:
        db.rollback()
        raise