from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

from schemas.user_settings import Currency


class ReceiptItem(BaseModel):

    name: str

    quantity: Decimal | None = Field(
        default=None,
        gt=0
    )

    unit_price: Decimal | None = Field(
        default=None,
        ge=0
    )

    total_price: Decimal | None = Field(
        default=None,
        ge=0
    )


class ReceiptResponse(BaseModel):

    merchant: str | None = None

    receipt_date: date | None = None

    currency: Currency | None = None

    subtotal: Decimal | None = Field(
        default=None,
        ge=0
    )

    tax: Decimal | None = Field(
        default=None,
        ge=0
    )

    total_amount: Decimal | None = Field(
        default=None,
        ge=0
    )

    suggested_category: str | None = None

    items: list[ReceiptItem] = Field(
        default_factory=list
    )

    raw_text: str

    confidence: float | None = Field(
        default=None,
        ge=0,
        le=1
    )

    requires_review: bool = True

    warnings: list[str] = Field(
        default_factory=list
    )


class ReceiptTransactionCreate(BaseModel):

    account_id: int = Field(gt=0)

    category_id: int | None = Field(
        default=None,
        gt=0
    )

    title: str = Field(
        min_length=1,
        max_length=200
    )

    amount: Decimal = Field(
        gt=0,
        max_digits=18,
        decimal_places=2
    )

    currency: Currency

    receipt_date: date

    note: str | None = Field(
        default=None,
        max_length=2000
    )