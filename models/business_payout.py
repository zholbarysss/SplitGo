from decimal import Decimal

from sqlalchemy import (
    Integer, String, Numeric,
    ForeignKey, DateTime,
    CheckConstraint, UniqueConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class BusinessPayout(Base):

    __tablename__ = "business_payouts"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    distribution_id: Mapped[int] = mapped_column(
        ForeignKey(
            "business_distributions.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        index=True
    )

    partner_id: Mapped[int] = mapped_column(
        ForeignKey(
            "business_partners.id",
            ondelete="RESTRICT"
        ),
        nullable=False,
        index=True
    )

    percentage: Mapped[Decimal] = mapped_column(
        Numeric(9, 6), nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2), nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20), default="pending"
    )

    paid_at = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "distribution_id",
            "partner_id",
            name="uq_business_payout_partner"
        ),
        CheckConstraint(
            "amount >= 0",
            name="ck_business_payouts_amount"
        ),
        CheckConstraint(
            "percentage >= 0 AND percentage <= 100",
            name="ck_business_payouts_percentage"
        ),
        CheckConstraint(
            "status IN ('pending', 'paid', 'cancelled')",
            name="ck_business_payouts_status"
        ),
    )