from datetime import datetime, timezone, timedelta
from decimal import Decimal
from calendar import monthrange

from fastapi import HTTPException
from sqlalchemy import select

from models.subscription import Subscription

from schemas.subscription import (
    SubscriptionCreate,
    SubscriptionUpdate
)


def get_subscription(
    db, user_id, subscription_id, lock=False
):

    statement = select(Subscription).where(
        Subscription.id == subscription_id,
        Subscription.user_id == user_id
    )

    if lock:
        statement = statement.with_for_update()

    subscription = db.scalar(statement)

    if subscription is None:

        raise HTTPException(
            404, "Subscription not found"
        )

    return subscription


def calculate_cost(subscription):

    amount = subscription.amount

    if subscription.billing_cycle == "weekly":

        yearly = amount * 52
        monthly = yearly / 12

    elif subscription.billing_cycle == "monthly":

        monthly = amount
        yearly = amount * 12

    else:

        yearly = amount
        monthly = amount / 12

    return (
        monthly.quantize(Decimal("0.01")),
        yearly.quantize(Decimal("0.01"))
    )


def subscription_to_dict(subscription):

    monthly, yearly = calculate_cost(subscription)

    today = datetime.now(timezone.utc).date()

    days = (
        subscription.next_payment_date - today
    ).days

    return {
        "id": subscription.id,
        "user_id": subscription.user_id,
        "name": subscription.name,
        "amount": subscription.amount,
        "currency": subscription.currency,
        "billing_cycle": subscription.billing_cycle,
        "next_payment_date": subscription.next_payment_date,
        "category": subscription.category,
        "color": subscription.color,
        "icon": subscription.icon,
        "is_active": subscription.is_active,
        "note": subscription.note,
        "monthly_cost": monthly,
        "yearly_cost": yearly,
        "days_until_payment": days,
        "is_overdue": (
            days < 0 and subscription.is_active
        ),
        "created_at": subscription.created_at
    }


def create_subscription(
    db, user_id, data: SubscriptionCreate
):

    subscription = Subscription(
        user_id=user_id,
        **data.model_dump()
    )

    db.add(subscription)
    db.commit()
    db.refresh(subscription)

    return subscription_to_dict(subscription)


def get_subscriptions(
    db, user_id, include_inactive=False
):

    statement = select(Subscription).where(
        Subscription.user_id == user_id
    )

    if not include_inactive:

        statement = statement.where(
            Subscription.is_active.is_(True)
        )

    statement = statement.order_by(
        Subscription.next_payment_date
    )

    return [
        subscription_to_dict(subscription)
        for subscription in db.scalars(statement).all()
    ]


def get_details(db, user_id, subscription_id):

    return subscription_to_dict(
        get_subscription(
            db, user_id, subscription_id
        )
    )


def update_subscription(
    db, user_id, subscription_id, data: SubscriptionUpdate
):

    subscription = get_subscription(
        db, user_id, subscription_id, lock=True
    )

    for key, value in data.model_dump().items():

        setattr(subscription, key, value)

    db.commit()
    db.refresh(subscription)

    return subscription_to_dict(subscription)


def advance_date(current_date, billing_cycle):

    if billing_cycle == "weekly":

        return current_date + timedelta(days=7)

    months = (
        1 if billing_cycle == "monthly" else 12
    )

    month_index = (
        current_date.year * 12
        + current_date.month - 1
        + months
    )

    year, month = divmod(month_index, 12)

    month += 1

    day = min(
        current_date.day,
        monthrange(year, month)[1]
    )

    return current_date.replace(
        year=year,
        month=month,
        day=day
    )


def mark_paid(db, user_id, subscription_id):

    subscription = get_subscription(
        db, user_id, subscription_id, lock=True
    )

    if not subscription.is_active:

        raise HTTPException(
            400, "Subscription is inactive"
        )

    try:

        subscription.next_payment_date = advance_date(
            subscription.next_payment_date,
            subscription.billing_cycle
        )

    except (ValueError, OverflowError):

        raise HTTPException(
            400, "Next payment date is out of range"
        )

    db.commit()
    db.refresh(subscription)

    return subscription_to_dict(subscription)


def delete_subscription(db, user_id, subscription_id):

    subscription = get_subscription(
        db, user_id, subscription_id, lock=True
    )

    db.delete(subscription)
    db.commit()

    return {"message": "Subscription deleted"}


def get_summary(db, user_id):

    subscriptions = get_subscriptions(db, user_id)

    totals = {}

    for subscription in subscriptions:

        currency = subscription["currency"]

        if currency not in totals:

            totals[currency] = {
                "monthly": Decimal("0"),
                "yearly": Decimal("0")
            }

        totals[currency]["monthly"] += (
            subscription["monthly_cost"]
        )

        totals[currency]["yearly"] += (
            subscription["yearly_cost"]
        )

    return {
        "active_subscriptions": len(subscriptions),
        "costs_by_currency": totals
    }