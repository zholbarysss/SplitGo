from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator
)

from schemas.user_settings import Currency


BudgetPeriod = Literal[
    "weekly",
    "monthly",
    "yearly",
    "custom"
]


class BudgetCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str = Field(
        min_length=1,
        max_length=100
    )

    category_id: int | None = Field(
        default=None,
        gt=0
    )

    amount: Decimal = Field(
        gt=0,
        max_digits=18,
        decimal_places=2
    )

    currency: Currency = "KZT"

    period: BudgetPeriod = "monthly"

    start_date: date

    end_date: date

    color: str = Field(
        default="#6333f5",
        pattern=r"^#[0-9A-Fa-f]{6}$"
    )

    icon: str = Field(
        default="wallet",
        min_length=1,
        max_length=50
    )

    is_active: bool = True

    @model_validator(mode="after")
    def validate_dates(self):

        if self.end_date < self.start_date:

            raise ValueError(
                "End date cannot be earlier than start date"
            )

        return self


class BudgetUpdate(BudgetCreate):
    pass


class BudgetResponse(BudgetCreate):

    id: int

    user_id: int

    category_name: str | None = None

    spent_amount: Decimal

    remaining_amount: Decimal

    progress: float

    is_exceeded: bool

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )