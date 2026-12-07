"""Datenmodelle (Pydantic) für API und interne Verarbeitung."""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class ChangeType(str, Enum):
    TIME_CHANGE = "TIME_CHANGE"
    AIRPORT_CHANGE = "AIRPORT_CHANGE"
    FLIGHT_NUMBER_CHANGE = "FLIGHT_NUMBER_CHANGE"
    CANCELLATION = "CANCELLATION"


class Severity(str, Enum):
    """Einstufung der Änderung – steuert, wie schnell und wie der Kunde informiert wird."""

    MINOR = "MINOR"  # Information optional, keine Handlung nötig
    RELEVANT = "RELEVANT"  # Kunde informieren
    SIGNIFICANT = "SIGNIFICANT"  # Kunde informieren + Alternativen/Rücktrittsrecht prüfen


class NotificationStatus(str, Enum):
    DRAFT = "DRAFT"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class Flight(BaseModel):
    flight_number: str = Field(examples=["XQ 932"])
    departure_airport: str = Field(min_length=3, max_length=3, examples=["LEJ"])
    arrival_airport: str = Field(min_length=3, max_length=3, examples=["HRG"])
    departure_time: datetime


class Booking(BaseModel):
    booking_id: str
    customer_name: str
    customer_email: str
    brand: str = Field(examples=["SunTrips", "LMX"])
    destination: str
    flight: Flight


class FlightUpdate(BaseModel):
    """Meldung des externen Flugdaten-Partners (siehe docs/02-planung/partner-api.openapi.yaml)."""

    update_id: str
    original_flight_number: str
    original_departure_time: datetime
    new_flight_number: str | None = None
    new_departure_airport: str | None = None
    new_departure_time: datetime | None = None
    cancelled: bool = False
    reported_at: datetime


class DetectedChange(BaseModel):
    booking_id: str
    update_id: str
    change_types: list[ChangeType]
    delay_minutes: int
    severity: Severity
    summary: str


class Notification(BaseModel):
    id: int
    booking_id: str
    update_id: str
    severity: Severity
    subject: str
    body: str
    status: NotificationStatus
    generated_by: str  # "openai" oder "template"
    created_at: datetime
    decided_at: datetime | None = None
    decided_by: str | None = None


class Decision(BaseModel):
    agent: str = Field(min_length=2, examples=["service.mueller"])
