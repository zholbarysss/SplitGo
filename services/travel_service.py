from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from collections import defaultdict

from fastapi import HTTPException
from sqlalchemy import select

from models.trip import Trip
from models.trip_expense import TripExpense

from services.currency_service import find_rate


ZERO = Decimal("0")
CENT = Decimal("0.01")
MAX_AMOUNT = Decimal("9999999999999999.99")


def get_trip(db, user_id, trip_id, lock=False):

    statement = select(Trip).where(
        Trip.id == trip_id,
        Trip.user_id == user_id
    )

    if lock:
        statement = statement.with_for_update()

    trip = db.scalar(statement)

    if trip is None:
        raise HTTPException(404, "Trip not found")

    return trip


def load_expenses(db, trip_id):

    return list(
        db.scalars(
            select(TripExpense).where(
                TripExpense.trip_id == trip_id
            ).order_by(
                TripExpense.expense_date.desc()
            )
        ).all()
    )


def trip_to_dict(db, trip):

    expenses = load_expenses(db, trip.id)

    total = sum(
        (expense.converted_amount for expense in expenses),
        ZERO
    )

    today = datetime.now(timezone.utc).date()

    return {
        "id": trip.id,
        "user_id": trip.user_id,
        "name": trip.name,
        "destination": trip.destination,
        "budget": trip.budget,
        "currency": trip.currency,
        "start_date": trip.start_date,
        "end_date": trip.end_date,
        "description": trip.description,
        "status": trip.status,
        "color": trip.color,
        "total_expenses": total,
        "remaining_budget": trip.budget - total,
        "progress": (
            round(float(total / trip.budget * 100), 2)
            if trip.budget > 0 else 0
        ),
        "is_over_budget": total > trip.budget,
        "days_remaining": max(
            0, (trip.end_date - today).days
        ),
        "expense_count": len(expenses),
        "created_at": trip.created_at
    }


def create_trip(db, user_id, data):

    trip = Trip(
        user_id=user_id,
        **data.model_dump()
    )

    db.add(trip)
    db.commit()
    db.refresh(trip)

    return trip_to_dict(db, trip)


def get_trips(db, user_id, include_archived=False):

    statement = select(Trip).where(
        Trip.user_id == user_id
    )

    if not include_archived:

        statement = statement.where(
            Trip.status != "archived"
        )

    return [
        trip_to_dict(db, trip)
        for trip in db.scalars(
            statement.order_by(Trip.start_date.desc())
        ).all()
    ]


def get_details(db, user_id, trip_id):

    return trip_to_dict(
        db, get_trip(db, user_id, trip_id)
    )


def update_trip(db, user_id, trip_id, data):

    trip = get_trip(db, user_id, trip_id, lock=True)

    if (
        data.currency != trip.currency
        and load_expenses(db, trip.id)
    ):

        raise HTTPException(
            400,
            "Cannot change currency after adding expenses"
        )

    for key, value in data.model_dump().items():

        setattr(trip, key, value)

    db.commit()
    db.refresh(trip)

    return trip_to_dict(db, trip)


def delete_trip(db, user_id, trip_id):

    trip = get_trip(db, user_id, trip_id, lock=True)

    if load_expenses(db, trip.id):

        trip.status = "archived"
        db.commit()

        return {"message": "Trip archived"}

    db.delete(trip)
    db.commit()

    return {"message": "Trip deleted"}


def prepare_expense(db, user_id, trip, data):

    if trip.status == "archived":

        raise HTTPException(400, "Trip is archived")

    values = data.model_dump()

    if data.currency == trip.currency:

        if data.exchange_rate not in (None, Decimal("1")):
            raise HTTPException(
                400, "Same currency requires exchange rate 1"
            )

        rate = Decimal("1")

    elif data.exchange_rate is not None:

        rate = data.exchange_rate

    else:

        rate, _, _ = find_rate(
            db,
            user_id,
            data.currency,
            trip.currency
        )

    rate = rate.quantize(
        Decimal("0.0000000001"),
        rounding=ROUND_HALF_UP
    )

    if rate <= 0 or rate >= Decimal("10000000000"):

        raise HTTPException(400, "Invalid exchange rate")

    converted = (data.amount * rate).quantize(
        CENT,
        rounding=ROUND_HALF_UP
    )

    if converted <= 0 or converted > MAX_AMOUNT:

        raise HTTPException(400, "Invalid converted amount")

    values["exchange_rate"] = rate
    values["converted_amount"] = converted

    return values


def create_expense(db, user_id, trip_id, data):

    trip = get_trip(db, user_id, trip_id, lock=True)

    expense = TripExpense(
        trip_id=trip.id,
        **prepare_expense(db, user_id, trip, data)
    )

    db.add(expense)
    db.commit()
    db.refresh(expense)

    return expense


def get_expenses(db, user_id, trip_id):

    trip = get_trip(db, user_id, trip_id)

    return load_expenses(db, trip.id)


def get_expense(db, trip_id, expense_id):

    expense = db.scalar(
        select(TripExpense).where(
            TripExpense.id == expense_id,
            TripExpense.trip_id == trip_id
        )
    )

    if expense is None:

        raise HTTPException(404, "Trip expense not found")

    return expense


def update_expense(db, user_id, trip_id, expense_id, data):

    trip = get_trip(db, user_id, trip_id, lock=True)

    expense = get_expense(db, trip.id, expense_id)

    values = prepare_expense(db, user_id, trip, data)

    for key, value in values.items():

        setattr(expense, key, value)

    db.commit()
    db.refresh(expense)

    return expense


def delete_expense(db, user_id, trip_id, expense_id):

    trip = get_trip(db, user_id, trip_id, lock=True)

    if trip.status == "archived":
        raise HTTPException(400, "Trip is archived")

    expense = get_expense(db, trip.id, expense_id)

    db.delete(expense)
    db.commit()

    return {"message": "Trip expense deleted"}


def get_analytics(db, user_id, trip_id):

    trip = get_trip(db, user_id, trip_id)

    expenses = load_expenses(db, trip.id)

    categories = defaultdict(lambda: ZERO)
    countries = defaultdict(lambda: ZERO)
    cities = defaultdict(lambda: ZERO)
    dates = defaultdict(lambda: ZERO)
    currencies = defaultdict(lambda: ZERO)

    total = ZERO

    for expense in expenses:

        amount = expense.converted_amount

        total += amount

        categories[expense.category] += amount
        countries[expense.country or "Unknown"] += amount
        cities[expense.city or "Unknown"] += amount

        dates[
            expense.expense_date.date().isoformat()
        ] += amount

        currencies[expense.currency] += expense.amount

    days = (trip.end_date - trip.start_date).days + 1

    return {
        "trip_id": trip.id,
        "currency": trip.currency,
        "budget": trip.budget,
        "total_expenses": total,
        "remaining_budget": trip.budget - total,
        "average_daily_expense": (
            total / days
        ).quantize(CENT),
        "expenses_by_category": dict(categories),
        "expenses_by_country": dict(countries),
        "expenses_by_city": dict(cities),
        "expenses_by_date": dict(dates),
        "expenses_by_currency": dict(currencies)
    }