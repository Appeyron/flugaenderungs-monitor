"""Erstellt Entwürfe für die Kundeninformation – per KI (OpenAI) oder per Vorlage als Fallback.

Wichtig (Human in the Loop): Entwürfe werden NIE automatisch versendet.
Eine Servicekraft prüft und gibt frei (siehe docs/05-betrieb/support-anleitung.md).
"""

from __future__ import annotations

import logging

from .models import Booking, DetectedChange, Severity

log = logging.getLogger(__name__)

SIGNATURE = "Viele Grüße\nDein {brand} Service-Team"

_NEXT_STEPS = {
    Severity.MINOR: "Für dich ändert sich nichts weiter. Bitte plane die neue Zeit für deine Anreise "
    "zum Flughafen ein.",
    Severity.RELEVANT: "Bitte prüfe die neuen Flugdaten. Deine Reiseunterlagen werden automatisch "
    "aktualisiert. Bei Fragen erreichst du uns jederzeit per Antwort auf diese E-Mail.",
    Severity.SIGNIFICANT: "Da es sich um eine erhebliche Änderung handelt, melden wir uns mit "
    "Alternativen bei dir. Du kannst die Änderung annehmen oder uns kontaktieren, um deine "
    "Möglichkeiten (z. B. Umbuchung oder Rücktritt) zu besprechen.",
}


def template_draft(booking: Booking, change: DetectedChange) -> tuple[str, str]:
    """Deterministische Vorlage – funktioniert ohne API-Key und ist testbar."""
    first_name = booking.customer_name.split()[0]
    subject = f"Wichtige Änderung zu deiner Reise nach {booking.destination} ({booking.booking_id})"
    body = (
        f"Hallo {first_name},\n\n"
        f"für deinen Flug {booking.flight.flight_number} am "
        f"{booking.flight.departure_time:%d.%m.%Y um %H:%M} Uhr "
        f"ab {booking.flight.departure_airport} gibt es eine Änderung: {change.summary}.\n\n"
        f"{_NEXT_STEPS[change.severity]}\n\n" + SIGNATURE.format(brand=booking.brand)
    )
    return subject, body


def ai_draft(booking: Booking, change: DetectedChange, api_key: str, model: str) -> tuple[str, str] | None:
    """Formuliert den Vorlagentext per LLM freundlicher. Gibt None bei Fehlern zurück (-> Fallback)."""
    try:
        from openai import OpenAI
    except ImportError:  # pragma: no cover - optionale Abhängigkeit
        log.warning("openai-Paket nicht installiert, nutze Vorlage")
        return None

    subject, base_body = template_draft(booking, change)
    prompt = (
        "Du bist Servicemitarbeiter eines Reiseveranstalters. Formuliere die folgende "
        "Kundeninformation empathisch, klar und kurz (max. 120 Wörter) auf Deutsch, Du-Form. "
        "Erfinde KEINE Fakten, Entschädigungen oder Zusagen. Behalte alle Daten exakt bei.\n\n"
        f"{base_body}"
    )
    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            timeout=15,
        )
        text = (response.choices[0].message.content or "").strip()
        return (subject, text) if text else None
    except Exception as exc:  # noqa: BLE001 - Fallback ist gewollt, Fehler wird geloggt
        log.warning("KI-Entwurf fehlgeschlagen (%s), nutze Vorlage", exc)
        return None


def create_draft(
    booking: Booking, change: DetectedChange, api_key: str | None, model: str
) -> tuple[str, str, str]:
    """Gibt (Betreff, Text, Quelle) zurück. Quelle ist 'openai' oder 'template'."""
    if api_key:
        result = ai_draft(booking, change, api_key, model)
        if result:
            return result[0], result[1], "openai"
    subject, body = template_draft(booking, change)
    return subject, body, "template"
