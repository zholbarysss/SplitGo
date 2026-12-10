from sqlalchemy import (
    Boolean,
    true,
    Integer,
    String,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint
)

from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Category(Base):

    __tablename__ = "categories"

    __table_args__ = (

        CheckConstraint(
            "type IN ('income', 'expense')",
            name="ck_categories_type"
        ),

        UniqueConstraint(
            "user_id",
            "name",
            "type",
            name="uq_categories_user_name_type"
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

    type: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    icon: Mapped[str] = mapped_column(
        String(50),
        default="tag",
        nullable=False
    )

    color: Mapped[str] = mapped_column(
        String(20),
        default="#6333f5",
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=true())
