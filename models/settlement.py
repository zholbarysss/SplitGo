from decimal import Decimal

from sqlalchemy import (
    Integer, Numeric, ForeignKey,
    DateTime, Text, CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Settlement(Base):

    __tablename__ = "settlements"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    group_id: Mapped[int] = mapped_column(
        ForeignKey("groups.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    from_member_id: Mapped[int] = mapped_column(
        ForeignKey("group_members.id", ondelete="CASCADE"),
        nullable=False
    )

    to_member_id: Mapped[int] = mapped_column(
        ForeignKey("group_members.id", ondelete="CASCADE"),
        nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(18, 2), nullable=False
    )

    note = mapped_column(
        Text, nullable=True
    )

    settlement_date = mapped_column(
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
            name="ck_settlements_amount"
        ),
        CheckConstraint(
            "from_member_id <> to_member_id",
            name="ck_settlements_members"
        ),
    )