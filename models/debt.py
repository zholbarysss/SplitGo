from decimal import Decimal

from sqlalchemy import (
    Integer, String, Numeric, Date, DateTime,
    ForeignKey, Text, CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Debt(Base):

    __tablename__ = "debts"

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

    person: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    type: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2), nullable=False
    )

    currency: Mapped[str] = mapped_column(
        String(3), default="KZT"
    )

    interest_rate: Mapped[Decimal] = mapped_column(
        Numeric(8, 4), default=Decimal("0")
    )

    due_date = mapped_column(
        Date, nullable=True
    )

    note = mapped_column(
        Text, nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(20), default="active"
    )

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="ck_debts_amount"
        ),
        CheckConstraint(
            "interest_rate >= 0",
            name="ck_debts_interest"
        ),
        CheckConstraint(
            "type IN ('borrowed', 'lent', 'loan', 'installment')",
            name="ck_debts_type"
        ),
        CheckConstraint(
            "status IN ('active', 'paid', 'archived')",
            name="ck_debts_status"
        ),
    )