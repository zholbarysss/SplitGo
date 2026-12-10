from decimal import Decimal

from sqlalchemy import (
    Integer, String, Numeric,
    DateTime, ForeignKey,
    Boolean, CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class BusinessPartner(Base):

    __tablename__ = "business_partners"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    business_id: Mapped[int] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    email = mapped_column(
        String(255), nullable=True
    )

    role: Mapped[str] = mapped_column(
        String(100), default="Partner"
    )

    ownership_percentage: Mapped[Decimal] = mapped_column(
        Numeric(9, 6), default=Decimal("0")
    )

    profit_percentage: Mapped[Decimal] = mapped_column(
        Numeric(9, 6), default=Decimal("0")
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True
    )

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "ownership_percentage >= 0 AND ownership_percentage <= 100",
            name="ck_business_partners_ownership"
        ),
        CheckConstraint(
            "profit_percentage >= 0 AND profit_percentage <= 100",
            name="ck_business_partners_profit"
        ),
    )