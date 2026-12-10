from datetime import datetime
from decimal import Decimal

from pydantic import (
    BaseModel, ConfigDict, Field,
    model_validator
)

from schemas.user_settings import Currency


class ExchangeRateCreate(BaseModel):

    base_currency: Currency
    target_currency: Currency

    rate: Decimal = Field(
        gt=0,
        max_digits=20,
        decimal_places=10
    )

    @model_validator(mode="after")
    def validate_currencies(self):

        if self.base_currency == self.target_currency:

            raise ValueError(
                "Currencies must be different"
            )

        return self


class ExchangeRateResponse(ExchangeRateCreate):

    id: int
    user_id: int

    source: str

    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CurrencyConvertRequest(BaseModel):

    amount: Decimal = Field(
        ge=0,
        max_digits=18,
        decimal_places=2
    )

    from_currency: Currency
    to_currency: Currency


class CurrencyConvertResponse(BaseModel):

    amount: Decimal

    from_currency: Currency
    to_currency: Currency

    rate: Decimal

    converted_amount: Decimal

    source: str

    updated_at: datetime | None = None