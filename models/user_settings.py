from sqlalchemy import (
    Integer,
    String,
    Boolean,
    ForeignKey
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class UserSettings(Base):

    __tablename__ = "user_settings"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    language: Mapped[str] = mapped_column(
        String(10),
        default="en",
        nullable=False
    )

    theme: Mapped[str] = mapped_column(
        String(20),
        default="light",
        nullable=False
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        default="KZT",
        nullable=False
    )

    date_format: Mapped[str] = mapped_column(
        String(20),
        default="DD.MM.YYYY",
        nullable=False
    )

    accent_color: Mapped[str] = mapped_column(
        String(20),
        default="#6333f5",
        nullable=False
    )

    notifications_enabled: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    privacy_mode: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    show_dashboard_balance: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    show_dashboard_income: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    show_dashboard_expenses: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )