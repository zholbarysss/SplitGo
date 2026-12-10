from datetime import datetime, timezone
from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator
)

from schemas.user_settings import Currency


TransactionType = Literal[
    "income",
    "expense",
    "transfer"
]


class TransactionCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    account_id: int = Field(gt=0)

    destination_account_id: int | None = Field(
        default=None,
        gt=0
    )

    category_id: int | None = Field(
        default=None,
        gt=0
    )

    title: str = Field(
        min_length=1,
        max_length=200
    )

    type: TransactionType

    amount: Decimal = Field(
        gt=0,
        max_digits=18,
        decimal_places=2
    )

    destination_amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=18,
        decimal_places=2
    )

    note: str | None = Field(
        default=None,
        max_length=2000
    )

    transaction_date: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @field_validator("transaction_date")
    @classmethod
    def validate_date(cls, value):

        if value.tzinfo is None:
            raise ValueError(
                "Transaction date must include a timezone"
            )

        return value.astimezone(timezone.utc)

    @model_validator(mode="after")
    def validate_transaction(self):

        if self.type == "transfer":

            if self.destination_account_id is None:
                raise ValueError(
                    "Destination account is required"
                )

            if self.destination_account_id == self.account_id:
                raise ValueError(
                    "Source and destination accounts must differ"
                )

            if self.destination_amount is None:
                raise ValueError(
                    "Destination amount is required"
                )

            if self.category_id is not None:
                raise ValueError(
                    "Transfers cannot have a category"
                )

        else:

            if self.category_id is None:
                raise ValueError("Category is required for income and expenses")

            if self.destination_account_id is not None:
                raise ValueError(
                    "Destination account is only allowed for transfers"
                )

            if self.destination_amount is not None:
                raise ValueError(
                    "Destination amount is only allowed for transfers"
                )

        return self


class TransactionUpdate(TransactionCreate):
    pass


class TransactionResponse(BaseModel):

    id: int

    user_id: int

    account_id: int

    destination_account_id: int | None

    category_id: int | None

    title: str

    type: TransactionType

    amount: Decimal

    currency: Currency

    destination_amount: Decimal | None

    exchange_rate: Decimal | None

    note: str | None

    transaction_date: datetime

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)