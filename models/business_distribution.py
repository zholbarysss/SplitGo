from decimal import Decimal

from sqlalchemy import (
    Integer, String, Numeric,
    ForeignKey, DateTime, Text,
    CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class BusinessDistribution(Base):

    __tablename__ = "business_distributions"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    business_id: Mapped[int] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2), nullable=False
    )

    method: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20), default="draft"
    )

    note = mapped_column(
        Text, nullable=True
    )

    distribution_date = mapped_column(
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
            name="ck_business_distributions_amount"
        ),
        CheckConstraint(
            "method IN ('equal', 'ownership', 'contribution', 'custom')",
            name="ck_business_distributions_method"
        ),
        CheckConstraint(
            "status IN ('draft', 'confirmed', 'cancelled')",
            name="ck_business_distributions_status"
        ),
    )