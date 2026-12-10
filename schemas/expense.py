from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator
)


class ExpenseCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    group_id: int = Field(gt=0)

    title: str = Field(
        min_length=1,
        max_length=200
    )

    amount: Decimal = Field(
        gt=0,
        max_digits=18,
        decimal_places=2
    )

    paid_by: str = Field(
        min_length=1,
        max_length=100
    )


class ExpenseUpdate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    group_id: int | None = Field(
        default=None,
        gt=0
    )

    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=200
    )

    amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=18,
        decimal_places=2
    )

    paid_by: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    @field_validator(
        "group_id",
        "title",
        "amount",
        "paid_by"
    )
    @classmethod
    def reject_null(cls, value):

        if value is None:

            raise ValueError(
                "Field cannot be null"
            )

        return value


class ExpenseResponse(BaseModel):

    id: int
    group_id: int

    title: str
    amount: Decimal
    paid_by: str

    model_config = ConfigDict(
        from_attributes=True
    )