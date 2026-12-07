from datetime import datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import BASE_DIR, Settings
from app.main import create_app
from app.models import Booking, Flight


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        db_path=tmp_path / "test.db",
        bookings_seed=BASE_DIR / "data" / "bookings.json",
        minor_threshold_min=60,
        significant_threshold_min=300,
        openai_api_key=None,  # Tests laufen immer ohne KI (deterministisch, kostenlos)
        openai_model="gpt-4o-mini",
    )


@pytest.fixture
def client(settings: Settings) -> TestClient:
    return TestClient(create_app(settings))


@pytest.fixture
def booking() -> Booking:
    return Booking(
        booking_id="T-1",
        customer_name="Erika Mustermann",
        customer_email="erika@example.org",
        brand="SunTrips",
        destination="Mauritius",
        flight=Flight(
            flight_number="DE 2316",
            departure_airport="FRA",
            arrival_airport="MRU",
            departure_time=datetime(2027, 2, 14, 21, 15),
        ),
    )
