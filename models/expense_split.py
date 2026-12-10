from decimal import Decimal

from sqlalchemy import (
    Integer, String, Numeric,
    ForeignKey, CheckConstraint,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class ExpenseSplit(Base):

    __tablename__ = "expense_splits"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    expense_id: Mapped[int] = mapped_column(
        ForeignKey("expenses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    member_id: Mapped[int] = mapped_column(
        ForeignKey("group_members.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    split_type: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    value: Mapped[Decimal] = mapped_column(
        Numeric(18, 6), nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2), nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "expense_id",
            "member_id",
            name="uq_expense_split_member"
        ),
        CheckConstraint(
            "split_type IN ('equal', 'percentage', 'exact', 'shares')",
            name="ck_expense_splits_type"
        ),
        CheckConstraint(
            "amount >= 0 AND value >= 0",
            name="ck_expense_splits_amount"
        ),
    )