from decimal import Decimal

from sqlalchemy import (
    Integer, String, Numeric,
    DateTime, ForeignKey,
    CheckConstraint, UniqueConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class ExchangeRate(Base):

    __tablename__ = "exchange_rates"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    base_currency: Mapped[str] = mapped_column(
        String(3), nullable=False
    )

    target_currency: Mapped[str] = mapped_column(
        String(3), nullable=False
    )

    rate: Mapped[Decimal] = mapped_column(
        Numeric(20, 10), nullable=False
    )

    source: Mapped[str] = mapped_column(
        String(50), default="manual"
    )

    updated_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "base_currency",
            "target_currency",
            name="uq_exchange_rates_pair"
        ),
        CheckConstraint(
            "rate > 0",
            name="ck_exchange_rates_positive"
        ),
        CheckConstraint(
            "base_currency <> target_currency",
            name="ck_exchange_rates_currencies"
        ),
    )