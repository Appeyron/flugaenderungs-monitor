from datetime import UTC, datetime

import pytest

from app.detection import classify, detect_changes, matches
from app.models import ChangeType, FlightUpdate, Severity

ORIGINAL = datetime(2027, 2, 14, 21, 15)


def make_update(**kwargs) -> FlightUpdate:
    base = {
        "update_id": "U-1",
        "original_flight_number": "DE 2316",
        "original_departure_time": ORIGINAL,
        "reported_at": datetime(2026, 12, 7, tzinfo=UTC),
    }
    base.update(kwargs)
    return FlightUpdate(**base)


def test_matches_ignores_spaces_and_case(booking):
    assert matches(booking, make_update(original_flight_number="de2316"))


def test_no_match_on_other_date(booking):
    assert not matches(booking, make_update(original_departure_time=datetime(2027, 2, 15, 21, 15)))


def test_no_change_returns_none(booking):
    assert classify(booking, make_update(new_departure_time=ORIGINAL)) is None


@pytest.mark.parametrize(
    ("minutes", "expected"),
    [
        (25, Severity.MINOR),
        (59, Severity.MINOR),
        (60, Severity.RELEVANT),
        (299, Severity.RELEVANT),
        (300, Severity.SIGNIFICANT),
        (-120, Severity.RELEVANT),  # Vorverlegung zählt genauso
        (-400, Severity.SIGNIFICANT),
    ],
)
def test_time_change_thresholds(booking, minutes, expected):
    from datetime import timedelta

    change = classify(booking, make_update(new_departure_time=ORIGINAL + timedelta(minutes=minutes)))
    assert change.severity == expected
    assert change.delay_minutes == minutes
    assert ChangeType.TIME_CHANGE in change.change_types


def test_cancellation_is_significant(booking):
    change = classify(booking, make_update(cancelled=True))
    assert change.severity == Severity.SIGNIFICANT
    assert change.change_types == [ChangeType.CANCELLATION]
    assert "annulliert" in change.summary


def test_airport_change_is_significant(booking):
    change = classify(booking, make_update(new_departure_airport="MUC"))
    assert change.severity == Severity.SIGNIFICANT
    assert "MUC" in change.summary


def test_flight_number_only_is_relevant(booking):
    change = classify(booking, make_update(new_flight_number="DE 2318"))
    assert change.severity == Severity.RELEVANT


def test_thresholds_are_configurable(booking):
    from datetime import timedelta

    update = make_update(new_departure_time=ORIGINAL + timedelta(minutes=120))
    change = classify(booking, update, minor_threshold_min=30, significant_threshold_min=90)
    assert change.severity == Severity.SIGNIFICANT


def test_detect_changes_filters_unaffected(booking):
    other = booking.model_copy(update={"booking_id": "T-2"})
    other.flight = other.flight.model_copy(update={"flight_number": "XQ 1"})
    results = detect_changes([booking, other], make_update(cancelled=True))
    assert [r.booking_id for r in results] == ["T-1"]
