from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


Currency = Literal[
    "KZT", "USD", "EUR", "CZK", "GBP",
    "RUB", "TRY", "PLN", "CHF", "CNY",
    "AED", "CAD", "AUD", "SEK", "NOK"
]


class UserSettingsBase(BaseModel):

    language: Literal["en", "ru", "kk"] = "en"

    theme: Literal["light", "dark", "system"] = "light"

    currency: Currency = "KZT"

    date_format: Literal[
        "DD.MM.YYYY",
        "MM/DD/YYYY",
        "YYYY-MM-DD"
    ] = "DD.MM.YYYY"

    accent_color: str = Field(
        default="#6333f5",
        pattern=r"^#[0-9A-Fa-f]{6}$"
    )

    notifications_enabled: bool = True

    privacy_mode: bool = False

    show_dashboard_balance: bool = True

    show_dashboard_income: bool = True

    show_dashboard_expenses: bool = True


class UserSettingsUpdate(UserSettingsBase):
    pass


class UserSettingsResponse(UserSettingsBase):

    id: int

    user_id: int

    model_config = ConfigDict(from_attributes=True)