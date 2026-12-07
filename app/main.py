"""FastAPI-Anwendung: Partner-Schnittstelle, Service-Oberfläche und Betriebs-Endpunkte."""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from . import __version__
from .config import BASE_DIR, Settings, get_settings
from .detection import detect_changes
from .models import Booking, Decision, FlightUpdate, Notification, NotificationStatus
from .notifier import create_draft
from .store import Store

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("flugaenderungs-monitor")

templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    store = Store(settings.db_path)
    if not store.list_bookings():
        count = store.seed_bookings(settings.bookings_seed)
        log.info("%s Demo-Buchungen geladen", count)

    app = FastAPI(
        title="Flugänderungs-Monitor",
        version=__version__,
        description=(
            "Erkennt Flugplanänderungen des Flugdaten-Partners, ordnet sie Buchungen zu, "
            "stuft sie ein und erstellt Entwürfe für die Kundeninformation (Freigabe durch den Service)."
        ),
    )
    app.state.store = store
    app.state.settings = settings
    app.state.started_at = time.time()

    # --- Betrieb (ITIL Service Operation) ---------------------------------
    @app.get("/health", tags=["Betrieb"])
    def health() -> dict:
        """Status für Monitoring. Liefert 503, wenn die Datenbank nicht erreichbar ist."""
        try:
            db_ok = store.ping()
        except Exception:  # noqa: BLE001
            db_ok = False
        if not db_ok:
            raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "database unavailable")
        return {
            "status": "ok",
            "version": __version__,
            "uptime_seconds": int(time.time() - app.state.started_at),
            "ai_enabled": bool(settings.openai_api_key),
        }

    @app.get("/api/stats", tags=["Betrieb"])
    def stats() -> dict:
        return store.stats()

    # --- Partner-Schnittstelle ---------------------------------------------
    @app.post("/api/flight-updates", status_code=status.HTTP_202_ACCEPTED, tags=["Partner"])
    def receive_flight_update(update: FlightUpdate) -> dict:
        """Nimmt eine Flugplanänderung des Partners entgegen (idempotent über update_id)."""
        if not store.save_update(update.update_id, update.model_dump_json()):
            return {"update_id": update.update_id, "status": "duplicate", "affected_bookings": 0}

        changes = detect_changes(
            store.list_bookings(),
            update,
            settings.minor_threshold_min,
            settings.significant_threshold_min,
        )
        for change in changes:
            booking = store.get_booking(change.booking_id)
            subject, body, source = create_draft(
                booking, change, settings.openai_api_key, settings.openai_model
            )
            store.add_notification(
                change.booking_id, change.update_id, change.severity, subject, body, source
            )
        log.info("Update %s verarbeitet: %s Buchungen betroffen", update.update_id, len(changes))
        return {
            "update_id": update.update_id,
            "status": "processed",
            "affected_bookings": len(changes),
            "changes": [c.model_dump() for c in changes],
        }

    # --- Service-Arbeitsplatz ---------------------------------------------
    @app.get("/api/bookings", response_model=list[Booking], tags=["Service"])
    def bookings() -> list[Booking]:
        return store.list_bookings()

    @app.get("/api/notifications", response_model=list[Notification], tags=["Service"])
    def notifications(status_filter: NotificationStatus | None = None) -> list[Notification]:
        return store.list_notifications(status_filter)

    def _decide(notification_id: int, new_status: NotificationStatus, decision: Decision):
        if not store.get_notification(notification_id):
            raise HTTPException(status.HTTP_404_NOT_FOUND, "notification not found")
        if not store.decide(notification_id, new_status, decision.agent):
            raise HTTPException(status.HTTP_409_CONFLICT, "notification already decided")
        log.info("Benachrichtigung %s -> %s durch %s", notification_id, new_status.value, decision.agent)
        return store.get_notification(notification_id)

    @app.post("/api/notifications/{notification_id}/approve", response_model=Notification, tags=["Service"])
    def approve(notification_id: int, decision: Decision):
        """Freigabe durch eine Servicekraft (Mailversand ist bewusst nicht Teil des Prototyps)."""
        return _decide(notification_id, NotificationStatus.APPROVED, decision)

    @app.post("/api/notifications/{notification_id}/reject", response_model=Notification, tags=["Service"])
    def reject(notification_id: int, decision: Decision):
        return _decide(notification_id, NotificationStatus.REJECTED, decision)

    # --- Demo --------------------------------------------------------------
    @app.post("/api/demo/simulate", tags=["Demo"])
    def simulate() -> dict:
        """Spielt Beispiel-Meldungen aus data/flight_updates.json ein."""
        payload = json.loads((BASE_DIR / "data" / "flight_updates.json").read_text(encoding="utf-8"))
        results = [receive_flight_update(FlightUpdate.model_validate(item)) for item in payload]
        return {"processed": len(results), "results": results}

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    def dashboard(request: Request):
        return templates.TemplateResponse(
            request,
            "index.html",
            {
                "notifications": store.list_notifications(),
                "stats": store.stats(),
                "version": __version__,
                "ai_enabled": bool(settings.openai_api_key),
            },
        )

    return app


app = create_app()
