from decimal import Decimal

from sqlalchemy import (
    Integer, String, Numeric, DateTime,
    ForeignKey, Text, CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class InvestmentTransaction(Base):

    __tablename__ = "investment_transactions"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    investment_id: Mapped[int] = mapped_column(
        ForeignKey(
            "investments.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    type: Mapped[str] = mapped_column(
        String(10), nullable=False
    )

    quantity: Mapped[Decimal] = mapped_column(
        Numeric(24, 8), nullable=False
    )

    price: Mapped[Decimal] = mapped_column(
        Numeric(24, 8), nullable=False
    )

    fee: Mapped[Decimal] = mapped_column(
        Numeric(18, 2), default=Decimal("0")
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
            "type IN ('buy', 'sell')",
            name="ck_investment_transactions_type"
        ),
        CheckConstraint(
            "quantity > 0 AND price > 0 AND fee >= 0",
            name="ck_investment_transactions_values"
        ),
    )