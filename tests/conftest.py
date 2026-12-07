from datetime import datetime

import pytest

from app.models import Booking, Flight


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
