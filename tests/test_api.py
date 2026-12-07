from app import __version__

UPDATE = {
    "update_id": "PARTNER-T-1",
    "original_flight_number": "DE 2316",
    "original_departure_time": "2027-02-14T21:15:00",
    "new_departure_time": "2027-02-15T03:40:00",
    "reported_at": "2026-12-07T06:00:00Z",
}


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["version"] == __version__
    assert body["ai_enabled"] is False


def test_seeded_bookings(client):
    assert len(client.get("/api/bookings").json()) == 6


def test_flight_update_creates_drafts_for_all_affected_bookings(client):
    response = client.post("/api/flight-updates", json=UPDATE)
    assert response.status_code == 202
    assert response.json()["affected_bookings"] == 2  # zwei SunTrips-Buchungen auf DE 2316

    drafts = client.get("/api/notifications").json()
    assert len(drafts) == 2
    assert all(d["status"] == "DRAFT" and d["severity"] == "SIGNIFICANT" for d in drafts)


def test_duplicate_update_is_idempotent(client):
    client.post("/api/flight-updates", json=UPDATE)
    second = client.post("/api/flight-updates", json=UPDATE).json()
    assert second["status"] == "duplicate"
    assert len(client.get("/api/notifications").json()) == 2


def test_invalid_payload_is_rejected(client):
    response = client.post("/api/flight-updates", json={"update_id": "x"})
    assert response.status_code == 422


def test_approval_workflow(client):
    client.post("/api/flight-updates", json=UPDATE)
    draft_id = client.get("/api/notifications").json()[0]["id"]

    approved = client.post(f"/api/notifications/{draft_id}/approve", json={"agent": "service.demo"})
    assert approved.status_code == 200
    assert approved.json()["status"] == "APPROVED"
    assert approved.json()["decided_by"] == "service.demo"

    again = client.post(f"/api/notifications/{draft_id}/reject", json={"agent": "service.demo"})
    assert again.status_code == 409


def test_unknown_notification_returns_404(client):
    response = client.post("/api/notifications/999/approve", json={"agent": "service.demo"})
    assert response.status_code == 404


def test_demo_simulation_and_dashboard(client):
    result = client.post("/api/demo/simulate").json()
    assert result["processed"] == 5
    stats = client.get("/api/stats").json()
    assert stats["DRAFT"] == 6  # 2 + 1 + 1 + 1 + 1
    page = client.get("/")
    assert page.status_code == 200
    assert "Flugänderungs-Monitor" in page.text
