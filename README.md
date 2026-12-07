# ✈️ Flugänderungs-Monitor

[![CI](https://github.com/Appeyron/flugaenderungs-monitor/actions/workflows/ci.yml/badge.svg)](https://github.com/Appeyron/flugaenderungs-monitor/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue)
![Version](https://img.shields.io/badge/version-0.3.0-informational)

**Ein touristisches IT-Projekt von der Idee bis zum Betrieb:** Der Dienst nimmt Flugplanänderungen eines
externen Partners entgegen, findet alle betroffenen Buchungen, stuft die Änderung nach Schwere ein und legt dem
Servicecenter einen fertigen Textentwurf zur Freigabe vor (optional KI-formuliert).

> Demonstrationsprojekt von **Jens George** mit erfundenen Daten. Es zeigt meine Arbeitsweise als
> IT-Projektmanager: Anforderungen klären, mit Entwicklung und externen Partnern abstimmen, sauber ausliefern
> und betriebsfähig übergeben, strukturiert nach **ITIL**.

![Service-Arbeitsplatz](docs/img/service-arbeitsplatz.png)

## Das Problem

Fluggesellschaften ändern Flugpläne laufend. Bei einem dynamischen Reiseveranstalter betrifft eine Änderung
schnell viele Buchungen über mehrere Marken. Werden Kunden zu spät informiert, folgen Beschwerden, schlechte
Bewertungen und viel manuelle Arbeit im Service.

## Die Lösung

| Schritt | Was passiert |
|---|---|
| 1. Meldung | Partner sendet Änderung an `POST /api/flight-updates` (idempotent, validiert) |
| 2. Zuordnung | alle Buchungen mit gleicher Flugnummer + Abflugzeit werden gefunden |
| 3. Einstufung | 🔴 erheblich (Annullierung, Flughafenwechsel, ≥ 5 Std.) · 🟠 relevant (≥ 1 Std., neue Flugnr.) · 🟢 gering |
| 4. Entwurf | personalisierter Kundentext – per Vorlage oder per KI (mit automatischem Fallback) |
| 5. Freigabe | Servicekraft prüft und gibt frei – **nichts geht ungeprüft an Kunden** |

## Projektmanagement & ITIL: der Weg durch das Repo

| Phase | ITIL | Dokument |
|---|---|---|
| Initiierung | Strategie | [Projektsteckbrief](docs/01-initiierung/projektsteckbrief.md) – Ziele, Stakeholder, Risiken, Meilensteine |
| Planung | Service Design | [User Stories](docs/02-planung/anforderungen.md) · [SLA](docs/02-planung/sla.md) · [Schnittstellenvertrag (EN)](docs/02-planung/partner-interface.md) |
| Umsetzung | – | [Architektur & Entscheidungen](docs/03-umsetzung/architektur.md) · Code in [`app/`](app) · Tests in [`tests/`](tests) |
| Transition | Change, Release & Deployment | [Release-Plan](docs/04-transition/release-plan.md) · [Änderungsantrag RFC-001](docs/04-transition/rfc-001-schwellenwerte.md) · [CHANGELOG](CHANGELOG.md) · [Releases](../../releases) |
| Betrieb | Service Operation | [Runbook](docs/05-betrieb/runbook.md) · [Support-Anleitung](docs/05-betrieb/support-anleitung.md) · Vorlagen für [Störung/Problem/Änderung](.github/ISSUE_TEMPLATE) |
| Abschluss | Continual Improvement | [Lessons Learned & Roadmap](docs/06-abschluss/lessons-learned.md) |

**Automatisiert:** Jede Änderung durchläuft die [CI-Pipeline](.github/workflows/ci.yml) (Codequalität, 26 Tests,
Smoke-Test). Ein Versions-Tag erzeugt über den [Release-Workflow](.github/workflows/release.yml) ein
GitHub-Release mit Release-Notes aus dem CHANGELOG.

## Schnellstart

```bash
git clone https://github.com/Appeyron/flugaenderungs-monitor.git
cd flugaenderungs-monitor
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

- Service-Arbeitsplatz: <http://localhost:8000> → „Beispiel-Flugänderungen einspielen“
- API-Dokumentation: <http://localhost:8000/docs>
- Health-Check: <http://localhost:8000/health>
- Tests: `pytest`

KI-Entwürfe aktivieren: `.env.example` nach `.env` kopieren und `OPENAI_API_KEY` eintragen.
Entwicklung mit Claude Code und PyCharm: siehe [Anleitung](docs/claude-code-ubuntu.md).

## Technik

Python 3.11+ · FastAPI · Pydantic · SQLite · Jinja2 · OpenAI (optional) · pytest · ruff · GitHub Actions

## Lizenz

MIT
