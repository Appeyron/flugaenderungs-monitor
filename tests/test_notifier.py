from app.models import ChangeType, DetectedChange, Severity
from app.notifier import create_draft, template_draft


def make_change(severity: Severity) -> DetectedChange:
    return DetectedChange(
        booking_id="T-1",
        update_id="U-1",
        change_types=[ChangeType.TIME_CHANGE],
        delay_minutes=385,
        severity=severity,
        summary="Abflug 6 Std. 25 Min. später",
    )


def test_template_contains_key_facts(booking):
    subject, body = template_draft(booking, make_change(Severity.SIGNIFICANT))
    assert "T-1" in subject and "Mauritius" in subject
    assert body.startswith("Hallo Erika,")
    assert "DE 2316" in body and "14.02.2027 um 21:15" in body
    assert "6 Std. 25 Min. später" in body
    assert "Rücktritt" in body
    assert "SunTrips Service-Team" in body


def test_without_api_key_uses_template(booking):
    _, _, source = create_draft(booking, make_change(Severity.MINOR), api_key=None, model="x")
    assert source == "template"


def test_ai_failure_falls_back_to_template(booking, monkeypatch):
    monkeypatch.setattr("app.notifier.ai_draft", lambda *a, **k: None)
    _, _, source = create_draft(booking, make_change(Severity.RELEVANT), api_key="sk-test", model="x")
    assert source == "template"
