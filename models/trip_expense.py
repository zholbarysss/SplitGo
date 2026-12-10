from decimal import Decimal

from sqlalchemy import (
    Integer, String, Numeric,
    DateTime, ForeignKey, Text,
    CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class TripExpense(Base):

    __tablename__ = "trip_expenses"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    trip_id: Mapped[int] = mapped_column(
        ForeignKey("trips.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(200), nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(100), default="Other"
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2), nullable=False
    )

    currency: Mapped[str] = mapped_column(
        String(3), nullable=False
    )

    exchange_rate: Mapped[Decimal] = mapped_column(
        Numeric(20, 10), default=Decimal("1")
    )

    converted_amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2), nullable=False
    )

    country = mapped_column(
        String(100), nullable=True
    )

    city = mapped_column(
        String(100), nullable=True
    )

    note = mapped_column(
        Text, nullable=True
    )

    expense_date = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="ck_trip_expenses_amount"
        ),
        CheckConstraint(
            "exchange_rate > 0",
            name="ck_trip_expenses_rate"
        ),
        CheckConstraint(
            "converted_amount > 0",
            name="ck_trip_expenses_converted"
        ),
    )