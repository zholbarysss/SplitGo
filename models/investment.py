from decimal import Decimal

from sqlalchemy import (
    Integer, String, Numeric, DateTime,
    ForeignKey, CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Investment(Base):

    __tablename__ = "investments"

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

    symbol: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    asset_type: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    currency: Mapped[str] = mapped_column(
        String(3), default="USD"
    )

    current_price: Mapped[Decimal] = mapped_column(
        Numeric(24, 8), default=Decimal("0")
    )

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "current_price >= 0",
            name="ck_investments_price"
        ),
        CheckConstraint(
            "asset_type IN "
            "('stock', 'crypto', 'etf', 'bond', 'gold', 'other')",
            name="ck_investments_type"
        ),
    )