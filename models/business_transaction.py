from decimal import Decimal

from sqlalchemy import (
    Integer, String, Numeric,
    ForeignKey, DateTime, Text,
    CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class BusinessTransaction(Base):

    __tablename__ = "business_transactions"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    business_id: Mapped[int] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(200), nullable=False
    )

    type: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(100), default="Other"
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2), nullable=False
    )

    note = mapped_column(
        Text, nullable=True
    )

    transaction_date = mapped_column(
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
            "type IN ('revenue', 'expense')",
            name="ck_business_transactions_type"
        ),
        CheckConstraint(
            "amount > 0",
            name="ck_business_transactions_amount"
        ),
    )