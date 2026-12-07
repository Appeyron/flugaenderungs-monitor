"""Fachlogik: Zuordnung von Partner-Meldungen zu Buchungen und Einstufung der Änderung."""

from __future__ import annotations

from collections.abc import Iterable

from .models import Booking, ChangeType, DetectedChange, FlightUpdate, Severity


def matches(booking: Booking, update: FlightUpdate) -> bool:
    """Eine Meldung betrifft eine Buchung, wenn Flugnummer und geplante Abflugzeit übereinstimmen."""
    return (
        booking.flight.flight_number.replace(" ", "").upper()
        == update.original_flight_number.replace(" ", "").upper()
        and booking.flight.departure_time == update.original_departure_time
    )


def classify(
    booking: Booking,
    update: FlightUpdate,
    minor_threshold_min: int = 60,
    significant_threshold_min: int = 300,
) -> DetectedChange | None:
    """Ermittelt Art und Schwere einer Änderung. Gibt None zurück, wenn sich nichts ändert."""
    flight = booking.flight
    change_types: list[ChangeType] = []
    delay_minutes = 0

    if update.cancelled:
        change_types.append(ChangeType.CANCELLATION)
    else:
        if update.new_departure_time and update.new_departure_time != flight.departure_time:
            change_types.append(ChangeType.TIME_CHANGE)
            delta = update.new_departure_time - flight.departure_time
            delay_minutes = int(delta.total_seconds() // 60)
        if (
            update.new_departure_airport
            and update.new_departure_airport.upper() != flight.departure_airport.upper()
        ):
            change_types.append(ChangeType.AIRPORT_CHANGE)
        if (
            update.new_flight_number
            and update.new_flight_number.replace(" ", "").upper()
            != flight.flight_number.replace(" ", "").upper()
        ):
            change_types.append(ChangeType.FLIGHT_NUMBER_CHANGE)

    if not change_types:
        return None

    severity = _severity(change_types, delay_minutes, minor_threshold_min, significant_threshold_min)
    return DetectedChange(
        booking_id=booking.booking_id,
        update_id=update.update_id,
        change_types=change_types,
        delay_minutes=delay_minutes,
        severity=severity,
        summary=_summary(change_types, delay_minutes, update),
    )


def _severity(change_types: list[ChangeType], delay_minutes: int, minor: int, significant: int) -> Severity:
    if ChangeType.CANCELLATION in change_types or ChangeType.AIRPORT_CHANGE in change_types:
        return Severity.SIGNIFICANT
    shift = abs(delay_minutes)
    if shift >= significant:
        return Severity.SIGNIFICANT
    if shift >= minor:
        return Severity.RELEVANT
    if ChangeType.TIME_CHANGE in change_types:
        return Severity.MINOR
    # Nur Flugnummer geändert: Kunde muss es wissen (Check-in, Bordkarte)
    return Severity.RELEVANT


def _summary(change_types: list[ChangeType], delay_minutes: int, update: FlightUpdate) -> str:
    parts: list[str] = []
    if ChangeType.CANCELLATION in change_types:
        parts.append("Flug annulliert")
    if ChangeType.TIME_CHANGE in change_types:
        hours, minutes = divmod(abs(delay_minutes), 60)
        direction = "später" if delay_minutes > 0 else "früher"
        parts.append(f"Abflug {hours} Std. {minutes} Min. {direction}")
    if ChangeType.AIRPORT_CHANGE in change_types:
        parts.append(f"neuer Abflughafen {update.new_departure_airport}")
    if ChangeType.FLIGHT_NUMBER_CHANGE in change_types:
        parts.append(f"neue Flugnummer {update.new_flight_number}")
    return ", ".join(parts)


def detect_changes(
    bookings: Iterable[Booking],
    update: FlightUpdate,
    minor_threshold_min: int = 60,
    significant_threshold_min: int = 300,
) -> list[DetectedChange]:
    """Liefert alle betroffenen Buchungen inkl. Einstufung für eine Partner-Meldung."""
    results: list[DetectedChange] = []
    for booking in bookings:
        if matches(booking, update):
            change = classify(booking, update, minor_threshold_min, significant_threshold_min)
            if change:
                results.append(change)
    return results
