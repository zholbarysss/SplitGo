from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel, ConfigDict, Field, field_validator
)

from schemas.user_settings import Currency


DebtType = Literal[
    "borrowed", "lent", "loan", "installment"
]

DebtStatus = Literal[
    "active", "paid", "archived"
]


class DebtCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str = Field(min_length=1, max_length=100)

    person: str = Field(min_length=1, max_length=100)

    type: DebtType

    amount: Decimal = Field(
        gt=0, max_digits=18, decimal_places=2
    )

    currency: Currency = "KZT"

    interest_rate: Decimal = Field(
        default=0,
        ge=0,
        max_digits=8,
        decimal_places=4
    )

    due_date: date | None = None

    note: str | None = Field(
        default=None, max_length=2000
    )


class DebtUpdate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str | None = Field(
        default=None, min_length=1, max_length=100
    )

    person: str | None = Field(
        default=None, min_length=1, max_length=100
    )

    due_date: date | None = None

    note: str | None = Field(
        default=None, max_length=2000
    )

    is_archived: bool | None = None

    @field_validator("name", "person", "is_archived")
    @classmethod
    def reject_null(cls, value):

        if value is None:
            raise ValueError("Field cannot be null")

        return value


class DebtResponse(DebtCreate):

    id: int
    user_id: int

    paid_amount: Decimal
    remaining_amount: Decimal

    progress: float

    status: DebtStatus

    is_overdue: bool

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class DebtPaymentCreate(BaseModel):

    amount: Decimal = Field(
        gt=0, max_digits=18, decimal_places=2
    )

    note: str | None = Field(
        default=None, max_length=2000
    )

    payment_date: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @field_validator("payment_date")
    @classmethod
    def validate_date(cls, value):

        if value.utcoffset() is None:
            raise ValueError("Timezone is required")

        return value.astimezone(timezone.utc)


class DebtPaymentResponse(DebtPaymentCreate):

    id: int
    debt_id: int
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )