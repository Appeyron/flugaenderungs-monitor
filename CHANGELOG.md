# Changelog

Alle relevanten Änderungen dieses Projekts. Format nach [Keep a Changelog](https://keepachangelog.com/de/1.1.0/),
Versionierung nach [Semantic Versioning](https://semver.org/lang/de/).

## [Unreleased]

## [0.3.0] - 2026-12-07

Betriebsfähigkeit (ITIL Service Transition & Operation).

### Hinzugefügt
- Health-Check `/health` (Version, Laufzeit, KI-Status; 503 bei Datenbankfehler) und Kennzahlen `/api/stats`
- CI-Pipeline (Lint, Tests auf Python 3.11/3.12, Smoke-Test) und Release-Workflow für Tags
- Issue-Vorlagen für Störung, Problem, Änderungsantrag und User Story; Pull-Request-Checkliste
- Betriebsdoku: SLA, Runbook, Support-Anleitung, Release-Plan, Lessons Learned
- Anleitung für Claude Code + PyCharm unter Ubuntu, `CLAUDE.md`

### Geändert
- Schwellenwerte für die Einstufung sind konfigurierbar (RFC-001)

## [0.2.0] - 2026-12-07

Partner-Schnittstelle und Service-Arbeitsplatz.

### Hinzugefügt
- `POST /api/flight-updates` mit Validierung und Idempotenz über `update_id`
- Textentwürfe per Vorlage, optional per OpenAI mit automatischem Fallback
- Freigabe-Workflow (DRAFT → APPROVED/REJECTED) mit Kürzel und Zeitstempel
- Service-Arbeitsplatz (Weboberfläche) mit Demo-Daten
- Schnittstellenvertrag für den Partner (Englisch) und OpenAPI-Spezifikation

## [0.1.0] - 2026-12-07

Fachkonzept und Erkennungslogik.

### Hinzugefügt
- Projektsteckbrief, Anforderungen (User Stories), Architektur
- Zuordnung von Flugänderungen zu Buchungen und Einstufung (gering / relevant / erheblich)
- Unit-Tests für alle Einstufungsregeln
