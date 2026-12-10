from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator
)

from schemas.user_settings import Currency


SavingsStatus = Literal[
    "active",
    "completed",
    "archived"
]


ContributionType = Literal[
    "deposit",
    "withdrawal"
]


class SavingsGoalCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str = Field(
        min_length=1,
        max_length=100
    )

    description: str | None = Field(
        default=None,
        max_length=2000
    )

    target_amount: Decimal = Field(
        gt=0,
        max_digits=18,
        decimal_places=2
    )

    currency: Currency = "KZT"

    deadline: date | None = None

    color: str = Field(
        default="#6333f5",
        pattern=r"^#[0-9A-Fa-f]{6}$"
    )

    icon: str = Field(
        default="target",
        min_length=1,
        max_length=50
    )


class SavingsGoalUpdate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    description: str | None = Field(
        default=None,
        max_length=2000
    )

    target_amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=18,
        decimal_places=2
    )

    deadline: date | None = None

    color: str | None = Field(
        default=None,
        pattern=r"^#[0-9A-Fa-f]{6}$"
    )

    icon: str | None = Field(
        default=None,
        min_length=1,
        max_length=50
    )

    is_archived: bool | None = None

    @field_validator(
        "name",
        "target_amount",
        "color",
        "icon",
        "is_archived"
    )
    @classmethod
    def reject_null(cls, value):

        if value is None:

            raise ValueError(
                "Field cannot be null"
            )

        return value


class SavingsGoalResponse(SavingsGoalCreate):

    id: int

    user_id: int

    account_id: int | None = None

    saved_amount: Decimal

    remaining_amount: Decimal

    progress: float

    status: SavingsStatus

    days_remaining: int | None = None

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class SavingsContributionCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    type: ContributionType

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
        default_factory=lambda: datetime.now(
            timezone.utc
        )
    )

    @field_validator("contribution_date")
    @classmethod
    def validate_date(cls, value):

        if value.utcoffset() is None:

            raise ValueError(
                "Contribution date must include a timezone"
            )

        return value.astimezone(timezone.utc)


class SavingsContributionResponse(
    SavingsContributionCreate
):

    id: int

    goal_id: int

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )