from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel, ConfigDict, Field,
    model_validator
)


SplitType = Literal[
    "equal", "percentage", "exact", "shares"
]


class SplitMember(BaseModel):

    member_id: int = Field(gt=0)

    value: Decimal = Field(
        default=1,
        ge=0,
        max_digits=18,
        decimal_places=6
    )


class SplitCreate(BaseModel):

    split_type: SplitType = "equal"

    members: list[SplitMember] = Field(
        min_length=1,
        max_length=500
    )

    @model_validator(mode="after")
    def validate_members(self):

        ids = [
            member.member_id
            for member in self.members
        ]

        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate members")

        total = sum(
            (member.value for member in self.members),
            Decimal("0")
        )

        if self.split_type == "percentage":

            if total != Decimal("100"):
                raise ValueError(
                    "Percentages must equal 100"
                )

        elif self.split_type == "shares":

            if total <= 0:
                raise ValueError(
                    "Total shares must be positive"
                )

        elif self.split_type == "exact":

            if total <= 0:
                raise ValueError(
                    "Total amount must be positive"
                )

            for member in self.members:

                if member.value != member.value.quantize(
                    Decimal("0.01")
                ):
                    raise ValueError(
                        "Exact amounts require at most 2 decimal places"
                    )

        return self


class SmartExpenseCreate(SplitCreate):

    model_config = ConfigDict(str_strip_whitespace=True)

    group_id: int = Field(gt=0)

    title: str = Field(
        min_length=1, max_length=200
    )

    amount: Decimal = Field(
        gt=0, max_digits=18, decimal_places=2
    )

    paid_by_member_id: int = Field(gt=0)


class SplitPreviewRequest(SplitCreate):

    amount: Decimal = Field(
        gt=0, max_digits=18, decimal_places=2
    )


class SplitResponse(BaseModel):

    id: int
    expense_id: int
    member_id: int

    member_name: str

    split_type: SplitType

    value: Decimal
    amount: Decimal

    model_config = ConfigDict(from_attributes=True)


class SplitPreviewItem(BaseModel):

    member_id: int
    amount: Decimal


class SplitPreviewResponse(BaseModel):

    amount: Decimal

    split_type: SplitType

    splits: list[SplitPreviewItem]


class SmartExpenseResponse(BaseModel):

    id: int
    group_id: int

    title: str
    amount: Decimal
    paid_by: str

    splits: list[SplitResponse]