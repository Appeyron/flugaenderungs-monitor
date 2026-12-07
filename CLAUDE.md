# CLAUDE.md – Projektkontext für Claude Code

Diese Datei liest Claude Code automatisch beim Start im Projektordner.

## Projekt

Flugänderungs-Monitor: FastAPI-Dienst, der Flugplanänderungen eines Partners entgegennimmt, betroffenen
Buchungen zuordnet, nach Schwere einstuft und Textentwürfe zur Freigabe durch das Servicecenter erzeugt.
Demonstrationsprojekt für IT-Projektmanagement + ITIL. Dokumentation in `docs/` (nach Projektphasen).

## Befehle

```bash
source .venv/bin/activate              # virtuelle Umgebung
uvicorn app.main:app --reload          # App starten → http://localhost:8000
pytest                                 # Tests
ruff check . && ruff format .          # Lint + Formatierung
```

## Regeln für Änderungen

- Sprache: Code-Bezeichner Englisch, Kommentare/Doku Deutsch; Partner-Schnittstellendoku Englisch
- Fachlogik gehört nach `app/detection.py` und bleibt frei von I/O (testbar)
- **Nie** automatischen Kundenversand einbauen (Architekturentscheidung ADR-1, Human in the Loop)
- KI ist optional: Alles muss ohne `OPENAI_API_KEY` funktionieren (Fallback auf Vorlage)
- Jede Verhaltensänderung braucht einen Test; CI (Lint + Tests) muss grün sein
- Neue Konfiguration immer auch in `.env.example` eintragen
- Bei Releases: Version in `app/__init__.py` **und** `pyproject.toml` erhöhen, `CHANGELOG.md` pflegen,
  Tag `vX.Y.Z` setzen (Release-Workflow prüft Tag == Version)
- Partner-API geändert? `docs/02-planung/partner-api.openapi.json` neu erzeugen:
  `python -c "import json; from app.main import app; json.dump(app.openapi(), open('docs/02-planung/partner-api.openapi.json','w'), indent=2, ensure_ascii=False)"`

## Nicht anfassen

- `.env` (enthält Schlüssel, ist in `.gitignore`)
- `data/*.db` (lokale Datenbank)
