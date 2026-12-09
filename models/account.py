from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    Numeric,
    Boolean,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Account(Base):

    __tablename__ = "accounts"

    __table_args__ = (
        CheckConstraint(
            "account_type IN "
            "('debit', 'credit', 'cash', 'deposit', 'other')",
            name="ck_accounts_type"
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

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    bank: Mapped[str] = mapped_column(
        String(100),
        default="other",
        nullable=False
    )

    account_type: Mapped[str] = mapped_column(
        String(30),
        default="debit",
        nullable=False
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        default="KZT",
        nullable=False
    )

    initial_balance: Mapped[Decimal] = mapped_column(
        Numeric(18, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    balance: Mapped[Decimal] = mapped_column(
        Numeric(18, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    card_network: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    last_four: Mapped[str | None] = mapped_column(
        String(4),
        nullable=True
    )

    color: Mapped[str] = mapped_column(
        String(20),
        default="#6333f5",
        nullable=False
    )

    icon: Mapped[str] = mapped_column(
        String(50),
        default="wallet",
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )