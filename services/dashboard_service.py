from datetime import datetime, timezone, date
from decimal import Decimal
from collections import defaultdict

from fastapi import HTTPException
from sqlalchemy import select, func

from models.account import Account
from models.transaction import Transaction
from models.category import Category
from models.group import Group
from models.budget import Budget
from models.savings_goal import SavingsGoal
from models.trip import Trip
from models.business import Business

from services import (
    settings_service,
    debt_service,
    investment_service,
    subscription_service,
    savings_service,
    budget_service,
    currency_service
)


ZERO = Decimal("0")


def convert_value(
    db, user_id, amount, source, target, missing
):

    if amount == 0:
        return ZERO

    try:

        return currency_service.convert_amount(
            db, user_id, amount, source, target
        )["converted_amount"]

    except HTTPException as error:

        if error.status_code != 404:
            raise

        missing.add(f"{source}/{target}")

        return None


def sum_converted(db, user_id, values, currency, missing):

    total = ZERO
    complete = True

    for amount, source in values:

        converted = convert_value(
            db, user_id, amount, source, currency, missing
        )

        if converted is None:

            complete = False

        else:

            total += converted

    return total if complete else None


def count_rows(db, model, *conditions):

    return db.scalar(
        select(func.count()).select_from(model).where(
            *conditions
        )
    )


def get_summary(db, user_id):

    settings = settings_service.get_settings(db, user_id)

    currency = settings.currency

    missing = set()

    accounts = db.scalars(
        select(Account).where(
            Account.user_id == user_id,
            Account.is_active.is_(True)
        )
    ).all()

    transactions = db.scalars(
        select(Transaction).where(
            Transaction.user_id == user_id
        )
    ).all()

    balances = defaultdict(lambda: ZERO)

    for account in accounts:

        balances[account.currency] += account.balance

    total_balance = sum_converted(
        db, user_id,
        [(amount, code) for code, amount in balances.items()],
        currency, missing
    )

    income = sum_converted(
        db, user_id,
        [
            (item.amount, item.currency)
            for item in transactions
            if item.type == "income"
        ],
        currency, missing
    )

    expenses = sum_converted(
        db, user_id,
        [
            (item.amount, item.currency)
            for item in transactions
            if item.type == "expense"
        ],
        currency, missing
    )

    debts = debt_service.get_debts(db, user_id)

    investments = investment_service.get_investments(
        db, user_id
    )

    subscriptions = subscription_service.get_subscriptions(
        db, user_id
    )

    savings = savings_service.get_goals(db, user_id)

    def aggregate(items, field):

        return sum_converted(
            db, user_id,
            [
                (item[field], item["currency"])
                for item in items
            ],
            currency, missing
        )

    return {
        "main_currency": currency,
        "total_balance": total_balance,
        "total_income": income,
        "total_expenses": expenses,
        "net_cash_flow": (
            income - expenses
            if income is not None and expenses is not None
            else None
        ),
        "total_debt": aggregate(
            [
                debt for debt in debts
                if debt["type"] != "lent"
            ],
            "remaining_amount"
        ),
        "total_receivables": aggregate(
            [
                debt for debt in debts
                if debt["type"] == "lent"
            ],
            "remaining_amount"
        ),
        "investment_value": aggregate(
            investments, "current_value"
        ),
        "investment_profit": aggregate(
            investments, "total_profit"
        ),
        "monthly_subscriptions": aggregate(
            subscriptions, "monthly_cost"
        ),
        "total_savings": aggregate(
            savings, "saved_amount"
        ),
        "account_count": len(accounts),
        "transaction_count": len(transactions),
        "active_groups": count_rows(
            db, Group, Group.owner_id == user_id
        ),
        "active_budgets": count_rows(
            db, Budget,
            Budget.user_id == user_id,
            Budget.is_active.is_(True)
        ),
        "active_savings_goals": count_rows(
            db, SavingsGoal,
            SavingsGoal.user_id == user_id,
            SavingsGoal.status == "active"
        ),
        "active_trips": count_rows(
            db, Trip,
            Trip.user_id == user_id,
            Trip.status == "active"
        ),
        "active_businesses": count_rows(
            db, Business,
            Business.user_id == user_id,
            Business.status == "active"
        ),
        "balances_by_currency": dict(balances),
        "missing_exchange_rates": sorted(missing)
    }


def get_analytics(db, user_id, date_from=None, date_to=None):

    today = datetime.now(timezone.utc).date()

    date_from = date_from or date(today.year, 1, 1)
    date_to = date_to or today

    if date_from > date_to:

        raise HTTPException(400, "Invalid date range")

    settings = settings_service.get_settings(db, user_id)

    currency = settings.currency

    missing = set()

    categories = {
        category.id: category
        for category in db.scalars(
            select(Category).where(
                Category.user_id == user_id
            )
        ).all()
    }

    months = defaultdict(
        lambda: {"income": ZERO, "expenses": ZERO}
    )

    daily = defaultdict(lambda: ZERO)

    category_totals = defaultdict(lambda: ZERO)

    transactions = db.scalars(
        select(Transaction).where(
            Transaction.user_id == user_id
        )
    ).all()

    for transaction in transactions:

        day = transaction.transaction_date.astimezone(
            timezone.utc
        ).date()

        if not date_from <= day <= date_to:

            continue

        if transaction.type == "transfer":

            continue

        amount = convert_value(
            db, user_id,
            transaction.amount,
            transaction.currency,
            currency, missing
        )

        if amount is None:

            continue

        month = day.strftime("%Y-%m")

        if transaction.type == "income":

            months[month]["income"] += amount

        else:

            months[month]["expenses"] += amount

            daily[day] += amount

            category_totals[
                transaction.category_id
            ] += amount

    total = sum(category_totals.values(), ZERO)

    category_result = []

    for category_id, amount in category_totals.items():

        category = categories.get(category_id)

        category_result.append({
            "category": category.name if category else "Other",
            "amount": amount,
            "percentage": (
                round(float(amount / total * 100), 2)
                if total > 0 else 0
            ),
            "color": category.color if category else "#94a3b8"
        })

    return {
        "currency": currency,
        "date_from": date_from,
        "date_to": date_to,
        "monthly_cash_flow": [
            {
                "month": month,
                "income": values["income"],
                "expenses": values["expenses"],
                "net": values["income"] - values["expenses"]
            }
            for month, values in sorted(months.items())
        ],
        "expenses_by_category": category_result,
        "daily_expenses": [
            {"date": day, "amount": amount}
            for day, amount in sorted(daily.items())
        ],
        "missing_exchange_rates": sorted(missing)
    }


def get_alerts(db, user_id):

    alerts = []

    for debt in debt_service.get_debts(db, user_id):

        if debt["is_overdue"]:

            alerts.append({
                "type": "debt",
                "title": debt["name"],
                "message": "Debt payment is overdue",
                "severity": "warning",
                "entity_id": debt["id"]
            })

    for subscription in subscription_service.get_subscriptions(
        db, user_id
    ):

        if subscription["days_until_payment"] <= 3:

            alerts.append({
                "type": "subscription",
                "title": subscription["name"],
                "message": "Subscription payment due soon or overdue",
                "severity": "warning",
                "entity_id": subscription["id"]
            })

    return alerts


def get_dashboard(db, user_id, date_from=None, date_to=None):

    return {
        "summary": get_summary(db, user_id),
        "analytics": get_analytics(
            db, user_id, date_from, date_to
        ),
        "alerts": get_alerts(db, user_id)
    }