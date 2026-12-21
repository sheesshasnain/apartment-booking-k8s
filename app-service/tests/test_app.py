
from datetime import date, timedelta
from decimal import Decimal

from app.models import Apartment


def seed_apartment(db):
    apartment = Apartment(
        title="Test Apartment",
        description="Test property",
        city="Lahore",
        address="Gulberg",
        price_per_night=Decimal("5000.00"),
        bedrooms=2,
        is_active=True
    )

    db.add(apartment)
    db.commit()
    db.refresh(apartment)

    return apartment


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200


def test_ready(client):
    response = client.get("/ready")
    assert response.status_code == 200


def test_list_apartments(client, db_session):
    seed_apartment(db_session)

    response = client.get("/api/apartments")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_admin_can_create_apartment(client):
    response = client.post(
        "/api/apartments",
        headers=auth("admin-token"),
        json={
            "title": "New Apartment",
            "description": "Modern apartment",
            "city": "Lahore",
            "address": "DHA",
            "price_per_night": 7000,
            "bedrooms": 2
        }
    )

    assert response.status_code == 201


def test_user_cannot_create_apartment(client):
    response = client.post(
        "/api/apartments",
        headers=auth("user-token"),
        json={
            "title": "Unauthorized Apartment",
            "city": "Lahore",
            "address": "DHA",
            "price_per_night": 7000,
            "bedrooms": 2
        }
    )

    assert response.status_code == 403


def test_missing_token_rejected(client):
    response = client.post(
        "/api/bookings",
        json={
            "apartment_id": 1,
            "check_in": (date.today() + timedelta(days=10)).isoformat(),
            "check_out": (date.today() + timedelta(days=12)).isoformat()
        }
    )

    assert response.status_code == 401


def test_user_can_create_booking(client, db_session):
    apartment = seed_apartment(db_session)

    start = date.today() + timedelta(days=10)

    response = client.post(
        "/api/bookings",
        headers=auth("user-token"),
        json={
            "apartment_id": apartment.id,
            "check_in": start.isoformat(),
            "check_out": (start + timedelta(days=3)).isoformat()
        }
    )

    assert response.status_code == 201
    assert response.json()["user_id"] == 2
    assert response.json()["total_price"] == "15000.00"


def test_overlapping_booking_rejected(client, db_session):
    apartment = seed_apartment(db_session)

    start = date.today() + timedelta(days=10)

    first = {
        "apartment_id": apartment.id,
        "check_in": start.isoformat(),
        "check_out": (start + timedelta(days=3)).isoformat()
    }

    second = {
        "apartment_id": apartment.id,
        "check_in": (start + timedelta(days=1)).isoformat(),
        "check_out": (start + timedelta(days=4)).isoformat()
    }

    response1 = client.post(
        "/api/bookings",
        headers=auth("user-token"),
        json=first
    )

    response2 = client.post(
        "/api/bookings",
        headers=auth("user-token"),
        json=second
    )

    assert response1.status_code == 201
    assert response2.status_code == 409


def test_user_only_sees_own_bookings(client, db_session):
    apartment = seed_apartment(db_session)

    start = date.today() + timedelta(days=10)

    client.post(
        "/api/bookings",
        headers=auth("user-token"),
        json={
            "apartment_id": apartment.id,
            "check_in": start.isoformat(),
            "check_out": (start + timedelta(days=2)).isoformat()
        }
    )

    response = client.get(
        "/api/bookings",
        headers=auth("admin-token")
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_manager_can_view_all_bookings(client, db_session):
    apartment = seed_apartment(db_session)

    start = date.today() + timedelta(days=10)

    client.post(
        "/api/bookings",
        headers=auth("user-token"),
        json={
            "apartment_id": apartment.id,
            "check_in": start.isoformat(),
            "check_out": (start + timedelta(days=2)).isoformat()
        }
    )

    response = client.get(
        "/api/bookings",
        headers=auth("manager-token")
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
