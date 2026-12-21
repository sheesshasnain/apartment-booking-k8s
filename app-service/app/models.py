
from datetime import datetime, date

from sqlalchemy import (
    String,
    Integer,
    Boolean,
    Date,
    DateTime,
    Numeric,
    Index,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Apartment(Base):
    __tablename__ = "apartments"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(180))
    description: Mapped[str] = mapped_column(Text, default="")
    city: Mapped[str] = mapped_column(String(100), index=True)
    address: Mapped[str] = mapped_column(String(255))
    price_per_night: Mapped[float] = mapped_column(Numeric(10, 2))
    bedrooms: Mapped[int] = mapped_column(Integer)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )


class Booking(Base):
    __tablename__ = "bookings"

    __table_args__ = (
        Index(
            "ix_booking_apartment_dates",
            "apartment_id",
            "check_in",
            "check_out"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    # External user ID supplied by RBAC Service.
    # Deliberately no foreign key to an RBAC users table.
    user_id: Mapped[int] = mapped_column(Integer, index=True)

    apartment_id: Mapped[int] = mapped_column(Integer, index=True)

    check_in: Mapped[date] = mapped_column(Date)
    check_out: Mapped[date] = mapped_column(Date)

    total_price: Mapped[float] = mapped_column(Numeric(10, 2))

    status: Mapped[str] = mapped_column(
        String(20),
        default="confirmed"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )
