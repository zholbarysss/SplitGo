from decimal import Decimal

from sqlalchemy import (
    Integer, Numeric, ForeignKey,
    DateTime, Text, CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class DebtPayment(Base):

    __tablename__ = "debt_payments"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    debt_id: Mapped[int] = mapped_column(
        ForeignKey("debts.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2), nullable=False
    )

    note = mapped_column(
        Text, nullable=True
    )

    payment_date = mapped_column(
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
            name="ck_debt_payments_amount"
        ),
    )