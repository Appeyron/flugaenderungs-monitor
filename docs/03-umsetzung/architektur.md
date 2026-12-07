# Architektur

```mermaid
flowchart LR
    P[Flugdaten-Partner<br/>extern] -- POST /api/flight-updates --> API
    subgraph FAM[Flugänderungs-Monitor]
        API[FastAPI] --> D[Erkennung &amp; Einstufung<br/>detection.py]
        D --> N[Entwurf<br/>notifier.py]
        N -. optional .-> AI[(OpenAI)]
        API <--> DB[(SQLite)]
    end
    S[Servicecenter] -- Prüfen / Freigeben --> UI[Service-Arbeitsplatz /]
    UI --> API
    M[Monitoring] -- GET /health --> API
```

## Bausteine

| Modul | Aufgabe |
|---|---|
| `app/main.py` | API-Endpunkte, Service-Oberfläche, Health-Check |
| `app/detection.py` | Zuordnung Meldung → Buchungen, Einstufung (reine Fachlogik, gut testbar) |
| `app/notifier.py` | Textentwurf per Vorlage; optional KI-Umformulierung mit Fallback |
| `app/store.py` | Speicherung in SQLite (Buchungen, Meldungen, Entwürfe) |
| `app/config.py` | Konfiguration über Umgebungsvariablen / `.env` |

## Architekturentscheidungen

| Nr. | Entscheidung | Begründung |
|---|---|---|
| ADR-1 | **Human in the Loop**: kein automatischer Versand | Rechtlich sensible Kundenkommunikation; KI darf nichts zusagen |
| ADR-2 | **Idempotenz** über `update_id` | Partner wiederholt Meldungen bei Timeouts; keine doppelten Kundeninfos |
| ADR-3 | **KI nur als Verbesserung, nie als Voraussetzung** | Dienst funktioniert ohne API-Key und bei KI-Ausfall (Vorlage) |
| ADR-4 | **SQLite** im Prototyp | Kein Betriebsaufwand; Wechsel auf PostgreSQL für Pilot vorgesehen |
| ADR-5 | **Schwellenwerte konfigurierbar** | Fachliche/rechtliche Klärung offen; Änderung ohne Code-Release (Standard-Change) |
