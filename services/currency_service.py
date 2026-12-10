from decimal import Decimal, ROUND_HALF_UP

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from models.exchange_rate import ExchangeRate


def save_rate(db, user_id, data):

    rate = db.scalar(
        select(ExchangeRate).where(
            ExchangeRate.user_id == user_id,
            ExchangeRate.base_currency == data.base_currency,
            ExchangeRate.target_currency == data.target_currency
        ).with_for_update()
    )

    if rate is None:

        rate = ExchangeRate(
            user_id=user_id,
            **data.model_dump(),
            source="manual"
        )

        db.add(rate)

    else:

        rate.rate = data.rate
        rate.source = "manual"

    try:
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Exchange rate already exists")

    db.refresh(rate)

    return rate


def get_rates(db, user_id):

    return list(
        db.scalars(
            select(ExchangeRate).where(
                ExchangeRate.user_id == user_id
            )
        ).all()
    )


def find_rate(db, user_id, base, target):

    if base == target:

        return Decimal("1"), "identity", None

    direct = db.scalar(
        select(ExchangeRate).where(
            ExchangeRate.user_id == user_id,
            ExchangeRate.base_currency == base,
            ExchangeRate.target_currency == target
        )
    )

    if direct:

        return direct.rate, direct.source, direct.updated_at

    reverse = db.scalar(
        select(ExchangeRate).where(
            ExchangeRate.user_id == user_id,
            ExchangeRate.base_currency == target,
            ExchangeRate.target_currency == base
        )
    )

    if reverse:

        return (
            Decimal("1") / reverse.rate,
            reverse.source,
            reverse.updated_at
        )

    raise HTTPException(
        404,
        f"Exchange rate not found: {base}/{target}"
    )


def convert_amount(db, user_id, amount, base, target):

    rate, source, updated_at = find_rate(
        db, user_id, base, target
    )

    converted = (amount * rate).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )

    return {
        "amount": amount,
        "from_currency": base,
        "to_currency": target,
        "rate": rate,
        "converted_amount": converted,
        "source": source,
        "updated_at": updated_at
    }


def convert(db, user_id, data):

    return convert_amount(
        db,
        user_id,
        data.amount,
        data.from_currency,
        data.to_currency
    )


def delete_rate(db, user_id, rate_id):

    rate = db.scalar(
        select(ExchangeRate).where(
            ExchangeRate.id == rate_id,
            ExchangeRate.user_id == user_id
        )
    )

    if rate is None:

        raise HTTPException(404, "Exchange rate not found")

    db.delete(rate)
    db.commit()

    return {"message": "Exchange rate deleted"}