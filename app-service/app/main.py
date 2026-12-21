
from contextlib import asynccontextmanager
from datetime import date
from decimal import Decimal

from fastapi import FastAPI, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app import models, schemas
from app.dependencies import get_current_user, require_permission


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title="Apartment Booking App Service",
    version="1.1.0",
    lifespan=lifespan
)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/ready")
def ready(db: Session = Depends(get_db)):
    db.execute(select(1))
    return {"status": "ready"}


@app.get("/api/apartments", response_model=list[schemas.ApartmentOut])
def list_apartments(
    city: str | None = None,
    min_price: Decimal | None = Query(None, gt=0),
    max_price: Decimal | None = Query(None, gt=0),
    bedrooms: int | None = Query(None, ge=0),
    check_in: date | None = None,
    check_out: date | None = None,
    db: Session = Depends(get_db),
):
    stmt = select(models.Apartment).where(
        models.Apartment.is_active.is_(True)
    )

    if city:
        stmt = stmt.where(
            models.Apartment.city.ilike(f"%{city}%")
        )

    if min_price is not None:
        stmt = stmt.where(
            models.Apartment.price_per_night >= min_price
        )

    if max_price is not None:
        stmt = stmt.where(
            models.Apartment.price_per_night <= max_price
        )

    if bedrooms is not None:
        stmt = stmt.where(
            models.Apartment.bedrooms >= bedrooms
        )

    if check_in or check_out:
        if (
            not check_in
            or not check_out
            or check_out <= check_in
            or check_in < date.today()
        ):
            raise HTTPException(
                400,
                "Provide valid future check_in and check_out dates"
            )

        conflict = select(models.Booking.id).where(
            models.Booking.apartment_id == models.Apartment.id,
            models.Booking.status == "confirmed",
            models.Booking.check_in < check_out,
            models.Booking.check_out > check_in,
        ).exists()

        stmt = stmt.where(~conflict)

    return db.scalars(
        stmt.order_by(models.Apartment.id)
    ).all()


@app.get(
    "/api/apartments/{apartment_id}",
    response_model=schemas.ApartmentOut
)
def apartment_detail(
    apartment_id: int,
    db: Session = Depends(get_db)
):
    apartment = db.get(models.Apartment, apartment_id)

    if not apartment or not apartment.is_active:
        raise HTTPException(404, "Apartment not found")

    return apartment


@app.post(
    "/api/apartments",
    response_model=schemas.ApartmentOut,
    status_code=201
)
def create_apartment(
    payload: schemas.ApartmentIn,
    db: Session = Depends(get_db),
    user=Depends(require_permission("apartments:manage"))
):
    apartment = models.Apartment(**payload.model_dump())

    db.add(apartment)
    db.commit()
    db.refresh(apartment)

    return apartment


@app.put(
    "/api/apartments/{apartment_id}",
    response_model=schemas.ApartmentOut
)
def update_apartment(
    apartment_id: int,
    payload: schemas.ApartmentIn,
    db: Session = Depends(get_db),
    user=Depends(require_permission("apartments:manage"))
):
    apartment = db.get(models.Apartment, apartment_id)

    if not apartment:
        raise HTTPException(404, "Apartment not found")

    for key, value in payload.model_dump().items():
        setattr(apartment, key, value)

    db.commit()
    db.refresh(apartment)

    return apartment


@app.delete(
    "/api/apartments/{apartment_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_apartment(
    apartment_id: int,
    db: Session = Depends(get_db),
    user=Depends(require_permission("apartments:manage"))
):
    apartment = db.get(models.Apartment, apartment_id)

    if not apartment:
        raise HTTPException(404, "Apartment not found")

    apartment.is_active = False
    db.commit()


@app.post(
    "/api/bookings",
    response_model=schemas.BookingOut,
    status_code=201
)
def create_booking(
    payload: schemas.BookingCreate,
    db: Session = Depends(get_db),
    user=Depends(require_permission("bookings:create"))
):
    if (
        payload.check_in < date.today()
        or payload.check_out <= payload.check_in
    ):
        raise HTTPException(
            400,
            "Check-out must be after check-in and check-in cannot be in the past"
        )

    # Serialize concurrent booking requests for this apartment.
    apartment = db.scalar(
        select(models.Apartment)
        .where(models.Apartment.id == payload.apartment_id)
        .with_for_update()
    )

    if not apartment or not apartment.is_active:
        raise HTTPException(404, "Apartment not found")

    conflict = db.scalar(
        select(models.Booking.id).where(
            models.Booking.apartment_id == apartment.id,
            models.Booking.status == "confirmed",
            models.Booking.check_in < payload.check_out,
            models.Booking.check_out > payload.check_in
        ).limit(1).with_for_update()
    )

    if conflict:
        raise HTTPException(
            409,
            "Apartment is already booked for overlapping dates"
        )

    nights = (payload.check_out - payload.check_in).days

    booking = models.Booking(
        user_id=user.id,
        apartment_id=apartment.id,
        check_in=payload.check_in,
        check_out=payload.check_out,
        total_price=(
            Decimal(str(apartment.price_per_night)) * nights
        )
    )

    db.add(booking)
    db.commit()
    db.refresh(booking)

    return booking


@app.get(
    "/api/bookings",
    response_model=list[schemas.BookingOut]
)
def list_bookings(
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    stmt = select(models.Booking)

    if "bookings:read_all" not in user.permissions:
        if "bookings:read_own" not in user.permissions:
            raise HTTPException(403, "Permission denied")

        stmt = stmt.where(
            models.Booking.user_id == user.id
        )

    return db.scalars(
        stmt.order_by(models.Booking.created_at.desc())
    ).all()


@app.delete(
    "/api/bookings/{booking_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    booking = db.get(models.Booking, booking_id)

    if not booking:
        raise HTTPException(404, "Booking not found")

    if "bookings:cancel_own" not in user.permissions:
        raise HTTPException(403, "Permission denied")

    if booking.user_id != user.id:
        raise HTTPException(
            403,
            "You can only cancel your own bookings"
        )

    booking.status = "cancelled"
    db.commit()
