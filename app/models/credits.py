from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Credits(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    issuance_date: Mapped[date] = mapped_column(Date, nullable=False)
    return_date: Mapped[date] = mapped_column(Date, nullable=False)
    actual_return_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    body: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    percent: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)

    payments: Mapped[list["Payments"]] = relationship(
        back_populates="credit", cascade="all, delete-orphan"
    )
