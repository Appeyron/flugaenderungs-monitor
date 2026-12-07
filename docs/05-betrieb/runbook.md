# Runbook – Betrieb Flugänderungs-Monitor

*ITIL: Service Operation. Für IT-Betrieb und Rufbereitschaft.*

## Starten / Stoppen

```bash
source .venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000        # Start
# Stop: Strg+C bzw. Dienst über systemd stoppen
```

## Prüfen, ob alles läuft

```bash
curl http://localhost:8000/health
# {"status":"ok","version":"0.3.0","uptime_seconds":..., "ai_enabled":false}
curl http://localhost:8000/api/stats
```

## Bekannte Störungen (Known Errors)

| Symptom | Ursache | Lösung |
|---|---|---|
| `/health` liefert **503** | Datenbankdatei nicht erreichbar (Rechte, Platte voll) | `ls -l data/`, `df -h`; Rechte prüfen, Platz schaffen, Dienst neu starten |
| Entwürfe kommen als „template“ statt „openai“ | API-Key fehlt/ungültig oder OpenAI nicht erreichbar | Log prüfen (`KI-Entwurf fehlgeschlagen`), Key in `.env` prüfen. **Kein P1** – Vorlage greift automatisch |
| Partner meldet HTTP **422** | Pflichtfeld fehlt oder Format falsch | Fehlerdetails aus Antwort an Partner geben (Schnittstellenvertrag Kap. 3) |
| Meldung erzeugt **keinen** Entwurf | Flugnummer/Abflugzeit passen zu keiner Buchung | Buchung prüfen; Abflugzeit muss exakt übereinstimmen (Zeitzone!) |
| Meldung als **duplicate** markiert | `update_id` wurde schon verarbeitet | gewolltes Verhalten (Idempotenz) |

## Datensicherung

```bash
mkdir -p backup && cp data/monitor.db "backup/monitor-$(date +%F-%H%M).db"
```

Vor jedem Deployment und täglich (Cron) ausführen.

## Eskalation

1. Störung als GitHub-Issue „Störung (Incident)“ mit Priorität anlegen
2. P1: sofort Projektleitung/Entwicklung informieren, Servicecenter über Ausfall informieren
   (Workaround: Flugänderungen manuell im Buchungssystem prüfen)
3. Bei wiederholten Störungen: Problem-Ticket für Ursachenanalyse
