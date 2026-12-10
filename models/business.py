from sqlalchemy import (
    Integer, String, Text,
    DateTime, ForeignKey,
    CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Business(Base):

    __tablename__ = "businesses"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    industry: Mapped[str] = mapped_column(
        String(100), default="Other"
    )

    description = mapped_column(
        Text, nullable=True
    )

    currency: Mapped[str] = mapped_column(
        String(3), default="KZT"
    )

    status: Mapped[str] = mapped_column(
        String(20), default="active"
    )

    color: Mapped[str] = mapped_column(
        String(20), default="#6333f5"
    )

    icon: Mapped[str] = mapped_column(
        String(50), default="briefcase"
    )

    created_at = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('active', 'archived')",
            name="ck_businesses_status"
        ),
    )