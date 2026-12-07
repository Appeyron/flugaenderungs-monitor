# Anforderungen (User Stories)

Priorisierung nach MoSCoW. Im echten Projekt liegen die Stories als GitHub-Issues
(Vorlage „User Story“) auf einem Projekt-Board mit den Spalten *Backlog → Bereit → In Arbeit → Review → Fertig*.

| ID | Story | Prio | Release | Akzeptanzkriterien (Auszug) |
|---|---|---|---|---|
| US-01 | Als **Flugdaten-Partner** möchte ich Änderungen über eine dokumentierte Schnittstelle melden, damit sie ohne E-Mail-Verkehr verarbeitet werden. | Must | v0.2.0 | Gültige Meldung → HTTP 202; ungültige → HTTP 422; doppelte `update_id` → `duplicate`, kein zweiter Entwurf |
| US-02 | Als **Servicecenter** möchte ich, dass eine Meldung automatisch allen betroffenen Buchungen zugeordnet wird. | Must | v0.1.0 | Zuordnung über Flugnummer (ohne Leerzeichen, Groß/Klein egal) + geplante Abflugzeit |
| US-03 | Als **Produktmanagement** möchte ich Änderungen nach Schwere einstufen, damit Erhebliches zuerst bearbeitet wird. | Must | v0.1.0 | Annullierung / Flughafenwechsel = erheblich; Zeitverschiebung ≥ 5 Std. = erheblich, ≥ 1 Std. = relevant, sonst gering; Schwellen konfigurierbar |
| US-04 | Als **Servicecenter** möchte ich einen fertigen Textentwurf, damit ich nur noch prüfen und freigeben muss. | Must | v0.2.0 | Entwurf enthält Name, Buchungsnr., Flug, alte Zeit, Änderung, nächste Schritte, Marke |
| US-05 | Als **Servicecenter** möchte ich Entwürfe freigeben oder ablehnen, damit nichts ungeprüft an Kunden geht. | Must | v0.2.0 | Status DRAFT → APPROVED/REJECTED mit Kürzel und Zeitstempel; zweite Entscheidung → HTTP 409 |
| US-06 | Als **Servicecenter** möchte ich freundlichere Texte per KI, damit die Kommunikation persönlicher wirkt. | Should | v0.2.0 | Nur mit API-Key aktiv; bei Fehler automatisch Vorlage; KI darf keine Zusagen erfinden |
| US-07 | Als **IT-Betrieb** möchte ich einen Health-Check, damit Monitoring Ausfälle erkennt. | Must | v0.3.0 | `/health` → 200 mit Version; 503 bei DB-Fehler |
| US-08 | Als **Geschäftsleitung** möchte ich Kennzahlen sehen (offen / freigegeben). | Could | v0.2.0 | Dashboard zeigt Zähler |
| US-09 | Als **Servicecenter** möchte ich freigegebene Nachrichten direkt versenden. | Won't (jetzt) | v1.x | Anbindung Mailsystem – nach Pilot |

## Definition of Done

- Code im Pull Request, CI grün (Lint, Tests, Smoke-Test)
- Akzeptanzkriterien als automatisierte Tests abgedeckt
- CHANGELOG und betroffene Doku aktualisiert
- Fachliche Abnahme durch den anfragenden Bereich

## Offene Punkte (vor Pilot zu klären)

1. **Schwellenwerte rechtlich prüfen:** Ab wann gilt eine Flugzeitänderung als erhebliche Vertragsänderung
   nach Pauschalreiserecht? Die Werte 60 / 300 Minuten sind **Arbeitsannahmen** und konfigurierbar.
2. **Datenschutz:** Speicherdauer der Entwürfe, Löschkonzept.
3. **Mehrsprachigkeit:** Benötigen Marken mit internationalen Kunden englische Texte?
