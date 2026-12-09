from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    Text,
    Numeric,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func
)

from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Transaction(Base):

    __tablename__ = "transactions"

    __table_args__ = (

        CheckConstraint(
            "amount > 0",
            name="ck_transactions_positive_amount"
        ),

        CheckConstraint(
            "type IN ('income', 'expense', 'transfer')",
            name="ck_transactions_type"
        ),

        CheckConstraint(
            """
            (
                type = 'transfer'
                AND destination_account_id IS NOT NULL
                AND destination_account_id <> account_id
                AND destination_amount IS NOT NULL
                AND destination_amount > 0
                AND category_id IS NULL
            )
            OR
            (
                type IN ('income', 'expense')
                AND destination_account_id IS NULL
                AND destination_amount IS NULL
            )
            """,
            name="ck_transactions_transfer_fields"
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

    account_id: Mapped[int] = mapped_column(
        ForeignKey("accounts.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )

    destination_account_id: Mapped[int | None] = mapped_column(
        ForeignKey("accounts.id", ondelete="RESTRICT"),
        nullable=True
    )

    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2),
        nullable=False
    )

    currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False
    )

    destination_amount: Mapped[Decimal | None] = mapped_column(
        Numeric(18, 2),
        nullable=True
    )

    exchange_rate: Mapped[Decimal | None] = mapped_column(
        Numeric(20, 10),
        nullable=True
    )

    note: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    transaction_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )