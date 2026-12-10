from decimal import Decimal

from sqlalchemy import (
    Integer, String, Numeric,
    ForeignKey, DateTime, Text,
    CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class BusinessContribution(Base):

    __tablename__ = "business_contributions"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    partner_id: Mapped[int] = mapped_column(
        ForeignKey("business_partners.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    type: Mapped[str] = mapped_column(
        String(20), default="investment"
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2), nullable=False
    )

    note = mapped_column(
        Text, nullable=True
    )

    contribution_date = mapped_column(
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
            name="ck_business_contributions_amount"
        ),
        CheckConstraint(
            "type IN ('investment', 'withdrawal')",
            name="ck_business_contributions_type"
        ),
    )