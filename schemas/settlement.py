from datetime import datetime, timezone
from decimal import Decimal

from pydantic import (
    BaseModel, ConfigDict, Field,
    model_validator, field_validator
)


class SettlementCreate(BaseModel):

    group_id: int = Field(gt=0)

    from_member_id: int = Field(gt=0)
    to_member_id: int = Field(gt=0)

    amount: Decimal = Field(
        gt=0,
        max_digits=18,
        decimal_places=2
    )

    note: str | None = Field(
        default=None, max_length=2000
    )

    settlement_date: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @model_validator(mode="after")
    def validate_members(self):

        if self.from_member_id == self.to_member_id:

            raise ValueError(
                "Sender and receiver must be different"
            )

        return self

    @field_validator("settlement_date")
    @classmethod
    def validate_date(cls, value):

        if value.utcoffset() is None:
            raise ValueError("Timezone is required")

        return value.astimezone(timezone.utc)


class SettlementResponse(SettlementCreate):

    id: int

    from_member_name: str
    to_member_name: str

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MemberBalance(BaseModel):

    member_id: int
    member_name: str

    balance: Decimal


class SettlementSuggestion(BaseModel):

    from_member_id: int
    from_member_name: str

    to_member_id: int
    to_member_name: str

    amount: Decimal


class SettlementPlanResponse(BaseModel):

    group_id: int

    balances: list[MemberBalance]

    suggested_payments: list[SettlementSuggestion]

    total_debt: Decimal

    payment_count: int

    is_settled: bool