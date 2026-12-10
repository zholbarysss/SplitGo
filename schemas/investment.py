from datetime import datetime, timezone
from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel, ConfigDict, Field, field_validator
)

from schemas.user_settings import Currency


AssetType = Literal[
    "stock", "crypto", "etf",
    "bond", "gold", "other", "deposit", "crowdfunding", "equity"
]


class InvestmentCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str = Field(
        min_length=1, max_length=100
    )

    symbol: str = Field(
        min_length=1, max_length=30
    )

    asset_type: AssetType

    currency: Currency = "USD"

    current_price: Decimal = Field(
        default=0,
        ge=0,
        max_digits=24,
        decimal_places=8
    )

    annual_rate: Decimal = Field(default=0, ge=0, le=100, decimal_places=4)

    @field_validator("symbol")
    @classmethod
    def uppercase_symbol(cls, value):

        return value.upper()


class InvestmentUpdate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    current_price: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=24,
        decimal_places=8
    )

    annual_rate: Decimal | None = Field(default=None, ge=0, le=100, decimal_places=4)

    @field_validator("name", "current_price", "annual_rate")
    @classmethod
    def reject_null(cls, value):

        if value is None:
            raise ValueError("Field cannot be null")

        return value


class InvestmentResponse(InvestmentCreate):

    id: int
    user_id: int

    quantity: Decimal
    average_buy_price: Decimal

    invested_amount: Decimal
    current_value: Decimal

    realized_profit: Decimal
    unrealized_profit: Decimal
    total_profit: Decimal

    roi: float

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class InvestmentTransactionCreate(BaseModel):

    type: Literal["buy", "sell"]

    quantity: Decimal = Field(
        gt=0,
        max_digits=24,
        decimal_places=8
    )

    price: Decimal = Field(
        gt=0,
        max_digits=24,
        decimal_places=8
    )

    fee: Decimal = Field(
        default=0,
        ge=0,
        max_digits=18,
        decimal_places=2
    )

    note: str | None = Field(
        default=None, max_length=2000
    )

    transaction_date: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @field_validator("transaction_date")
    @classmethod
    def validate_date(cls, value):

        if value.utcoffset() is None:
            raise ValueError("Timezone is required")

        return value.astimezone(timezone.utc)


class InvestmentTransactionResponse(
    InvestmentTransactionCreate
):

    id: int
    investment_id: int
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )