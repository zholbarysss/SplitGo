from decimal import Decimal

from sqlalchemy import (
    Integer, String, Numeric, Date,
    DateTime, Boolean, ForeignKey,
    Text, CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Subscription(Base):

    __tablename__ = "subscriptions"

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

    amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2), nullable=False
    )

    currency: Mapped[str] = mapped_column(
        String(3), default="KZT"
    )

    billing_cycle: Mapped[str] = mapped_column(
        String(20), default="monthly"
    )

    next_payment_date = mapped_column(
        Date, nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(100), default="Other"
    )

    color: Mapped[str] = mapped_column(
        String(20), default="#6333f5"
    )

    icon: Mapped[str] = mapped_column(
        String(50), default="repeat"
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    note = mapped_column(
        Text, nullable=True
    )

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="ck_subscriptions_amount"
        ),
        CheckConstraint(
            "billing_cycle IN ('weekly', 'monthly', 'yearly')",
            name="ck_subscriptions_cycle"
        ),
    )