from sqlalchemy import Integer, String, Numeric, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base
from decimal import Decimal


class Expense(Base):
    __tablename__ = "expenses"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    group_id: Mapped[int] = mapped_column(
        ForeignKey("groups.id"), nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    paid_by: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    group: Mapped["Group"] = relationship(
        back_populates="expenses"
    )