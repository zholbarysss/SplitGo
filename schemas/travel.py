from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel, ConfigDict, Field,
    model_validator, field_validator
)

from schemas.user_settings import Currency


TripStatus = Literal[
    "planned", "active", "completed", "archived"
]


class TripCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)

    destination: str = Field(min_length=1, max_length=200)

    budget: Decimal = Field(
        default=0, ge=0, max_digits=18, decimal_places=2
    )

    currency: Currency = "KZT"

    start_date: date
    end_date: date

    description: str | None = Field(
        default=None, max_length=2000
    )

    status: TripStatus = "planned"

    color: str = Field(
        default="#6333f5",
        pattern=r"^#[0-9A-Fa-f]{6}$"
    )

    @model_validator(mode="after")
    def validate_dates(self):

        if self.end_date < self.start_date:
            raise ValueError(
                "End date cannot be before start date"
            )

        return self


class TripUpdate(TripCreate):
    pass


class TripResponse(TripCreate):

    id: int
    user_id: int

    total_expenses: Decimal
    remaining_budget: Decimal

    progress: float
    is_over_budget: bool

    days_remaining: int
    expense_count: int

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TripExpenseCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)

    category: str = Field(
        default="Other",
        min_length=1,
        max_length=100
    )

    amount: Decimal = Field(
        gt=0, max_digits=18, decimal_places=2
    )

    currency: Currency = "KZT"

    exchange_rate: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=20,
        decimal_places=10
    )

    country: str | None = Field(
        default=None, max_length=100
    )

    city: str | None = Field(
        default=None, max_length=100
    )

    note: str | None = Field(
        default=None, max_length=2000
    )

    expense_date: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @field_validator("expense_date")
    @classmethod
    def validate_date(cls, value):

        if value.utcoffset() is None:
            raise ValueError("Timezone is required")

        return value.astimezone(timezone.utc)


class TripExpenseUpdate(TripExpenseCreate):
    pass


class TripExpenseResponse(TripExpenseCreate):

    id: int
    trip_id: int

    exchange_rate: Decimal
    converted_amount: Decimal

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TripAnalyticsResponse(BaseModel):

    trip_id: int
    currency: Currency

    budget: Decimal
    total_expenses: Decimal
    remaining_budget: Decimal

    average_daily_expense: Decimal

    expenses_by_category: dict[str, Decimal]
    expenses_by_country: dict[str, Decimal]
    expenses_by_city: dict[str, Decimal]
    expenses_by_date: dict[str, Decimal]
    expenses_by_currency: dict[str, Decimal]