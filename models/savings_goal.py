from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    Numeric,
    Date,
    DateTime,
    Text,
    ForeignKey,
    CheckConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class SavingsGoal(Base):

    __tablename__ = "savings_goals"

    __table_args__ = (
        CheckConstraint(
            "target_amount > 0",
            name="ck_savings_goals_positive_target"
        ),
        CheckConstraint(
            "status IN ('active', 'completed', 'archived')",
            name="ck_savings_goals_status"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    account_id: Mapped[int | None] = mapped_column(ForeignKey("accounts.id", ondelete="RESTRICT"), unique=True, nullable=True)

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    target_amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2),
        nullable=False
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        default="KZT",
        nullable=False
    )

    deadline: Mapped[date | None] = mapped_column(
        Date,
        nullable=True
    )

    color: Mapped[str] = mapped_column(
        String(20),
        default="#6333f5",
        nullable=False
    )

    icon: Mapped[str] = mapped_column(
        String(50),
        default="target",
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20),
        default="active",
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )