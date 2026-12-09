from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from schemas.user_settings import Currency


BillingCycle = Literal[
    "weekly", "monthly", "yearly"
]


class SubscriptionCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str = Field(
        min_length=1, max_length=100
    )

    amount: Decimal = Field(
        gt=0, max_digits=18, decimal_places=2
    )

    currency: Currency = "KZT"

    billing_cycle: BillingCycle = "monthly"

    next_payment_date: date

    category: str = Field(
        default="Other",
        min_length=1,
        max_length=100
    )

    color: str = Field(
        default="#6333f5",
        pattern=r"^#[0-9A-Fa-f]{6}$"
    )

    icon: str = Field(
        default="repeat",
        min_length=1,
        max_length=50
    )

    is_active: bool = True

    note: str | None = Field(
        default=None, max_length=2000
    )


class SubscriptionUpdate(SubscriptionCreate):
    pass


class SubscriptionResponse(SubscriptionCreate):

    id: int
    user_id: int

    monthly_cost: Decimal
    yearly_cost: Decimal

    days_until_payment: int

    is_overdue: bool

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )