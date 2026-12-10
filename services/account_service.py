from models.savings_goal import SavingsGoal
from fastapi import HTTPException

from sqlalchemy import select, or_
from sqlalchemy.orm import Session

from models.account import Account
from models.transaction import Transaction

from schemas.account import AccountCreate, AccountUpdate


def get_account(
    db: Session,
    user_id: int,
    account_id: int,
    lock: bool = False
):

    statement = select(Account).where(
        Account.id == account_id,
        Account.user_id == user_id
    )

    if lock:
        statement = statement.with_for_update()

    account = db.scalar(statement)

    if account is None:

        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    return account


def create_account(
    db: Session,
    user_id: int,
    data: AccountCreate
):

    account = Account(
        user_id=user_id,
        **data.model_dump(),
        balance=data.initial_balance
    )

    db.add(account)
    db.commit()
    db.refresh(account)

    return account


def get_accounts(
    db: Session,
    user_id: int,
    include_archived: bool = False
):

    statement = select(Account).where(
        Account.user_id == user_id
    )

    if not include_archived:

        statement = statement.where(
            Account.is_active.is_(True)
        )

    statement = statement.order_by(
        Account.created_at.desc()
    )

    return list(db.scalars(statement).all())


def update_account(
    db: Session,
    user_id: int,
    account_id: int,
    data: AccountUpdate
):

    account = get_account(
        db,
        user_id,
        account_id,
        lock=True
    )

    changes = data.model_dump(
        exclude_unset=True
    )

    for key, value in changes.items():

        setattr(account, key, value)

    db.commit()
    db.refresh(account)

    return account


def delete_account(
    db: Session,
    user_id: int,
    account_id: int
):

    account = get_account(
        db,
        user_id,
        account_id,
        lock=True
    )

    if db.scalar(select(SavingsGoal.id).where(SavingsGoal.account_id == account.id)) is not None:
        raise HTTPException(400, "Account is linked to a savings goal")
    transaction_id = db.scalar(
        select(Transaction.id)
        .where(
            or_(
                Transaction.account_id == account.id,
                Transaction.destination_account_id == account.id
            )
        )
        .limit(1)
    )

    if transaction_id is not None:

        account.is_active = False

        db.commit()

        return {
            "message": "Account archived successfully",
            "archived": True
        }

    db.delete(account)
    db.commit()

    return {
        "message": "Account deleted successfully",
        "archived": False
    }


def get_account_summary(
    db: Session,
    user_id: int
):

    accounts = get_accounts(db, user_id)

    balances = {}

    for account in accounts:

        currency = account.currency

        if currency not in balances:
            balances[currency] = account.balance

        else:
            balances[currency] += account.balance

    return {
        "total_accounts": len(accounts),
        "balances_by_currency": balances
    }