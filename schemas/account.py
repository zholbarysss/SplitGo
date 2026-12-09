from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator
)

from schemas.user_settings import Currency


AccountType = Literal[
    "debit",
    "credit",
    "cash",
    "deposit",
    "other"
]


CardNetwork = Literal[
    "visa",
    "mastercard",
    "amex",
    "unionpay",
    "other"
]


class AccountCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str = Field(
        min_length=1,
        max_length=100
    )

    bank: str = Field(
        default="other",
        min_length=1,
        max_length=100
    )

    account_type: AccountType = "debit"

    currency: Currency = "KZT"

    initial_balance: Decimal = Field(
        default=Decimal("0.00"),
        max_digits=18,
        decimal_places=2
    )

    card_network: CardNetwork | None = None

    last_four: str | None = Field(
        default=None,
        pattern=r"^[0-9]{4}$"
    )

    color: str = Field(
        default="#6333f5",
        pattern=r"^#[0-9A-Fa-f]{6}$"
    )

    icon: str = Field(
        default="wallet",
        min_length=1,
        max_length=50
    )


class AccountUpdate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    bank: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    account_type: AccountType | None = None

    card_network: CardNetwork | None = None

    last_four: str | None = Field(
        default=None,
        pattern=r"^[0-9]{4}$"
    )

    color: str | None = Field(
        default=None,
        pattern=r"^#[0-9A-Fa-f]{6}$"
    )

    icon: str | None = Field(
        default=None,
        min_length=1,
        max_length=50
    )

    is_active: bool | None = None

    @field_validator(
        "name",
        "bank",
        "account_type",
        "color",
        "icon",
        "is_active"
    )
    @classmethod
    def reject_null(cls, value):

        if value is None:
            raise ValueError("Field cannot be null")

        return value


class AccountResponse(BaseModel):

    id: int

    user_id: int

    name: str

    bank: str

    account_type: AccountType

    currency: Currency

    initial_balance: Decimal

    balance: Decimal

    card_network: CardNetwork | None

    last_four: str | None

    color: str

    icon: str

    is_active: bool

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)