from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator
)


CategoryType = Literal["income", "expense"]


class CategoryCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str = Field(
        min_length=1,
        max_length=100
    )

    type: CategoryType

    icon: str = Field(
        default="tag",
        min_length=1,
        max_length=50
    )

    color: str = Field(
        default="#6333f5",
        pattern=r"^#[0-9A-Fa-f]{6}$"
    )


class CategoryUpdate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True
    )

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    icon: str | None = Field(
        default=None,
        min_length=1,
        max_length=50
    )

    color: str | None = Field(
        default=None,
        pattern=r"^#[0-9A-Fa-f]{6}$"
    )

    is_active: bool | None = None

    @field_validator("name", "icon", "color", "is_active")
    @classmethod
    def reject_null(cls, value):

        if value is None:
            raise ValueError("Field cannot be null")

        return value


class CategoryResponse(BaseModel):

    id: int

    user_id: int

    name: str

    type: CategoryType

    icon: str

    color: str

    is_active: bool

    model_config = ConfigDict(from_attributes=True)