from datetime import datetime, timezone
from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel, ConfigDict, Field,
    EmailStr, field_validator, model_validator
)

from schemas.user_settings import Currency


BusinessStatus = Literal[
    "active", "archived"
]

ContributionType = Literal[
    "investment", "withdrawal"
]

BusinessTransactionType = Literal[
    "revenue", "expense"
]

DistributionMethod = Literal[
    "equal", "ownership", "contribution", "custom"
]

DistributionStatus = Literal[
    "draft", "confirmed", "cancelled"
]

PayoutStatus = Literal[
    "pending", "paid", "cancelled"
]


# BUSINESS


class BusinessCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(
        min_length=1, max_length=150
    )

    industry: str = Field(
        default="Other",
        min_length=1,
        max_length=100
    )

    description: str | None = Field(
        default=None, max_length=2000
    )

    currency: Currency = "KZT"

    status: BusinessStatus = "active"

    color: str = Field(
        default="#6333f5",
        pattern=r"^#[0-9A-Fa-f]{6}$"
    )

    icon: str = Field(
        default="briefcase",
        min_length=1,
        max_length=50
    )


class BusinessUpdate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=150
    )

    industry: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    description: str | None = Field(
        default=None,
        max_length=2000
    )

    status: BusinessStatus | None = None

    color: str | None = Field(
        default=None,
        pattern=r"^#[0-9A-Fa-f]{6}$"
    )

    icon: str | None = Field(
        default=None,
        min_length=1,
        max_length=50
    )

    @field_validator(
        "name", "industry", "status", "color", "icon"
    )
    @classmethod
    def reject_null(cls, value):

        if value is None:
            raise ValueError("Field cannot be null")

        return value


class BusinessResponse(BusinessCreate):

    id: int
    user_id: int

    total_capital: Decimal

    total_revenue: Decimal
    total_expenses: Decimal

    net_profit: Decimal

    distributed_profit: Decimal
    retained_profit: Decimal

    cash_balance: Decimal

    partner_count: int

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# BUSINESS PARTNERS


class PartnerCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(
        min_length=1, max_length=100
    )

    email: EmailStr | None = None

    role: str = Field(
        default="Partner",
        min_length=1,
        max_length=100
    )

    ownership_percentage: Decimal = Field(
        default=0,
        ge=0,
        le=100,
        max_digits=9,
        decimal_places=6
    )

    profit_percentage: Decimal = Field(
        default=0,
        ge=0,
        le=100,
        max_digits=9,
        decimal_places=6
    )

    is_active: bool = True


class PartnerUpdate(PartnerCreate):
    pass


class PartnerResponse(PartnerCreate):

    id: int
    business_id: int

    total_contributions: Decimal
    total_withdrawals: Decimal
    net_contribution: Decimal

    contribution_percentage: Decimal

    total_profit_received: Decimal
    pending_profit: Decimal

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# CAPITAL CONTRIBUTIONS


class ContributionCreate(BaseModel):

    partner_id: int = Field(gt=0)

    type: ContributionType = "investment"

    amount: Decimal = Field(
        gt=0,
        max_digits=18,
        decimal_places=2
    )

    note: str | None = Field(
        default=None,
        max_length=2000
    )

    contribution_date: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @field_validator("contribution_date")
    @classmethod
    def validate_date(cls, value):

        if value.utcoffset() is None:
            raise ValueError("Timezone is required")

        return value.astimezone(timezone.utc)


class ContributionResponse(ContributionCreate):

    id: int
    partner_name: str

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# BUSINESS TRANSACTIONS


class BusinessTransactionCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(
        min_length=1, max_length=200
    )

    type: BusinessTransactionType

    category: str = Field(
        default="Other",
        min_length=1,
        max_length=100
    )

    amount: Decimal = Field(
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

        if value.utcoffset() is None:
            raise ValueError("Timezone is required")

        return value.astimezone(timezone.utc)


class BusinessTransactionUpdate(
    BusinessTransactionCreate
):
    pass


class BusinessTransactionResponse(
    BusinessTransactionCreate
):

    id: int
    business_id: int

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# PROFIT DISTRIBUTION


class CustomProfitShare(BaseModel):

    partner_id: int = Field(gt=0)

    percentage: Decimal = Field(
        ge=0,
        le=100,
        max_digits=9,
        decimal_places=6
    )


class DistributionCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(
        min_length=1, max_length=150
    )

    amount: Decimal = Field(
        gt=0,
        max_digits=18,
        decimal_places=2
    )

    method: DistributionMethod = "contribution"

    custom_shares: list[CustomProfitShare] | None = None

    note: str | None = Field(
        default=None,
        max_length=2000
    )

    distribution_date: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @field_validator("distribution_date")
    @classmethod
    def validate_date(cls, value):

        if value.utcoffset() is None:
            raise ValueError("Timezone is required")

        return value.astimezone(timezone.utc)

    @model_validator(mode="after")
    def validate_shares(self):

        if self.method == "custom":

            if not self.custom_shares:
                raise ValueError(
                    "Custom shares are required"
                )

            ids = [
                share.partner_id
                for share in self.custom_shares
            ]

            if len(ids) != len(set(ids)):
                raise ValueError(
                    "Duplicate partners"
                )

            total = sum(
                (
                    share.percentage
                    for share in self.custom_shares
                ),
                Decimal("0")
            )

            if total != Decimal("100"):
                raise ValueError(
                    "Percentages must equal 100"
                )

        elif self.custom_shares is not None:

            raise ValueError(
                "Custom shares require custom method"
            )

        return self


# PAYOUTS


class PayoutResponse(BaseModel):

    id: int
    distribution_id: int

    partner_id: int
    partner_name: str

    percentage: Decimal
    amount: Decimal

    status: PayoutStatus

    paid_at: datetime | None

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DistributionResponse(BaseModel):

    id: int
    business_id: int

    title: str
    amount: Decimal

    method: DistributionMethod
    status: DistributionStatus

    note: str | None

    distribution_date: datetime
    created_at: datetime

    paid_amount: Decimal
    pending_amount: Decimal

    payouts: list[PayoutResponse]

    model_config = ConfigDict(from_attributes=True)


# BUSINESS ANALYTICS


class MonthlyBusinessAnalytics(BaseModel):

    month: str

    revenue: Decimal
    expenses: Decimal
    profit: Decimal


class PartnerAnalytics(BaseModel):

    partner_id: int
    partner_name: str

    net_contribution: Decimal

    ownership_percentage: Decimal
    contribution_percentage: Decimal

    profit_received: Decimal

    roi: float | None


class BusinessAnalyticsResponse(BaseModel):

    business_id: int
    currency: Currency

    total_capital: Decimal

    total_revenue: Decimal
    total_expenses: Decimal

    net_profit: Decimal

    profit_margin: float | None

    distributed_profit: Decimal
    paid_profit: Decimal
    retained_profit: Decimal

    cash_balance: Decimal

    roi: float | None

    expenses_by_category: dict[str, Decimal]
    revenue_by_category: dict[str, Decimal]

    monthly_analytics: list[MonthlyBusinessAnalytics]

    partners: list[PartnerAnalytics]