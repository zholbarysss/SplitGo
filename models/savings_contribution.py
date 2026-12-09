from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    Numeric,
    DateTime,
    Text,
    ForeignKey,
    CheckConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class SavingsContribution(Base):

    __tablename__ = "savings_contributions"

    __table_args__ = (
        CheckConstraint(
            "amount > 0",
            name="ck_savings_contributions_positive_amount"
        ),
        CheckConstraint(
            "type IN ('deposit', 'withdrawal')",
            name="ck_savings_contributions_type"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    goal_id: Mapped[int] = mapped_column(
        ForeignKey(
            "savings_goals.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2),
        nullable=False
    )

    note: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    contribution_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )