"""Zentrale Konfiguration über Umgebungsvariablen (siehe .env.example)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_dotenv(path: Path) -> None:
    """Minimaler .env-Loader, damit keine zusätzliche Abhängigkeit nötig ist."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    db_path: Path
    bookings_seed: Path
    # Schwellenwerte für die Einstufung (Minuten). Fachlich mit Produkt/Recht abzustimmen,
    # siehe docs/02-planung/anforderungen.md (Offene Punkte).
    minor_threshold_min: int
    significant_threshold_min: int
    openai_api_key: str | None
    openai_model: str


def get_settings() -> Settings:
    return Settings(
        db_path=Path(os.getenv("FAM_DB_PATH", BASE_DIR / "data" / "monitor.db")),
        bookings_seed=Path(os.getenv("FAM_BOOKINGS_SEED", BASE_DIR / "data" / "bookings.json")),
        minor_threshold_min=int(os.getenv("FAM_MINOR_THRESHOLD_MIN", "60")),
        significant_threshold_min=int(os.getenv("FAM_SIGNIFICANT_THRESHOLD_MIN", "300")),
        openai_api_key=os.getenv("OPENAI_API_KEY") or None,
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
    )
