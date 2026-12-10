from decimal import Decimal

from sqlalchemy import (
    Integer, String, Numeric, Date,
    DateTime, ForeignKey, Text,
    CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Trip(Base):

    __tablename__ = "trips"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    destination: Mapped[str] = mapped_column(
        String(200), nullable=False
    )

    budget: Mapped[Decimal] = mapped_column(
        Numeric(18, 2), default=Decimal("0")
    )

    currency: Mapped[str] = mapped_column(
        String(3), default="KZT"
    )

    start_date = mapped_column(
        Date, nullable=False
    )

    end_date = mapped_column(
        Date, nullable=False
    )

    description = mapped_column(
        Text, nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20), default="planned"
    )

    color: Mapped[str] = mapped_column(
        String(20), default="#6333f5"
    )

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "budget >= 0",
            name="ck_trips_budget"
        ),
        CheckConstraint(
            "end_date >= start_date",
            name="ck_trips_dates"
        ),
        CheckConstraint(
            "status IN ('planned', 'active', 'completed', 'archived')",
            name="ck_trips_status"
        ),
    )