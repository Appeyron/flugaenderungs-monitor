"""Persistenz mit SQLite (Standardbibliothek). Für den Prototyp bewusst schlank gehalten."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from .models import Booking, Notification, NotificationStatus, Severity

SCHEMA = """
CREATE TABLE IF NOT EXISTS bookings (
    booking_id TEXT PRIMARY KEY,
    payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS flight_updates (
    update_id TEXT PRIMARY KEY,
    payload TEXT NOT NULL,
    received_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id TEXT NOT NULL,
    update_id TEXT NOT NULL,
    severity TEXT NOT NULL,
    subject TEXT NOT NULL,
    body TEXT NOT NULL,
    status TEXT NOT NULL,
    generated_by TEXT NOT NULL,
    created_at TEXT NOT NULL,
    decided_at TEXT,
    decided_by TEXT,
    UNIQUE (booking_id, update_id)
);
"""


def _now() -> str:
    return datetime.now(UTC).isoformat()


class Store:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._conn() as conn:
            conn.executescript(SCHEMA)

    @contextmanager
    def _conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    # --- Health -----------------------------------------------------------
    def ping(self) -> bool:
        with self._conn() as conn:
            return conn.execute("SELECT 1").fetchone()[0] == 1

    # --- Buchungen --------------------------------------------------------
    def seed_bookings(self, seed_file: Path) -> int:
        data = json.loads(Path(seed_file).read_text(encoding="utf-8"))
        with self._conn() as conn:
            for item in data:
                booking = Booking.model_validate(item)
                conn.execute(
                    "INSERT OR REPLACE INTO bookings (booking_id, payload) VALUES (?, ?)",
                    (booking.booking_id, booking.model_dump_json()),
                )
        return len(data)

    def list_bookings(self) -> list[Booking]:
        with self._conn() as conn:
            rows = conn.execute("SELECT payload FROM bookings ORDER BY booking_id").fetchall()
        return [Booking.model_validate_json(r["payload"]) for r in rows]

    def get_booking(self, booking_id: str) -> Booking | None:
        with self._conn() as conn:
            row = conn.execute("SELECT payload FROM bookings WHERE booking_id = ?", (booking_id,)).fetchone()
        return Booking.model_validate_json(row["payload"]) if row else None

    # --- Partner-Meldungen ------------------------------------------------
    def save_update(self, update_id: str, payload: str) -> bool:
        """Speichert eine Meldung. False, wenn sie schon verarbeitet wurde (Idempotenz)."""
        with self._conn() as conn:
            cur = conn.execute(
                "INSERT OR IGNORE INTO flight_updates (update_id, payload, received_at) VALUES (?, ?, ?)",
                (update_id, payload, _now()),
            )
            return cur.rowcount == 1

    # --- Benachrichtigungen ----------------------------------------------
    def add_notification(
        self,
        booking_id: str,
        update_id: str,
        severity: Severity,
        subject: str,
        body: str,
        generated_by: str,
    ) -> int | None:
        with self._conn() as conn:
            cur = conn.execute(
                "INSERT OR IGNORE INTO notifications (booking_id, update_id, severity, subject, "
                "body, status, generated_by, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    booking_id,
                    update_id,
                    severity.value,
                    subject,
                    body,
                    NotificationStatus.DRAFT.value,
                    generated_by,
                    _now(),
                ),
            )
            return cur.lastrowid if cur.rowcount == 1 else None

    def list_notifications(self, status: NotificationStatus | None = None) -> list[Notification]:
        query = "SELECT * FROM notifications"
        params: tuple = ()
        if status:
            query += " WHERE status = ?"
            params = (status.value,)
        query += " ORDER BY CASE severity WHEN 'SIGNIFICANT' THEN 0 WHEN 'RELEVANT' THEN 1 ELSE 2 END, id"
        with self._conn() as conn:
            rows = conn.execute(query, params).fetchall()
        return [Notification.model_validate(dict(r)) for r in rows]

    def get_notification(self, notification_id: int) -> Notification | None:
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM notifications WHERE id = ?", (notification_id,)).fetchone()
        return Notification.model_validate(dict(row)) if row else None

    def decide(self, notification_id: int, status: NotificationStatus, agent: str) -> bool:
        with self._conn() as conn:
            cur = conn.execute(
                "UPDATE notifications SET status = ?, decided_at = ?, decided_by = ? "
                "WHERE id = ? AND status = ?",
                (status.value, _now(), agent, notification_id, NotificationStatus.DRAFT.value),
            )
            return cur.rowcount == 1

    def stats(self) -> dict[str, int]:
        with self._conn() as conn:
            rows = conn.execute("SELECT status, COUNT(*) AS n FROM notifications GROUP BY status").fetchall()
            bookings = conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
            updates = conn.execute("SELECT COUNT(*) FROM flight_updates").fetchone()[0]
        result = {s.value: 0 for s in NotificationStatus}
        result.update({r["status"]: r["n"] for r in rows})
        result["bookings"] = bookings
        result["flight_updates"] = updates
        return result
