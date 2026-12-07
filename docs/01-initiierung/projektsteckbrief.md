# Projektsteckbrief: Flugänderungs-Monitor

| | |
|---|---|
| **Projekt** | Flugänderungs-Monitor (FAM) |
| **Projektleitung** | Jens George (IT-Projektmanagement) |
| **Auftraggeber** | Geschäftsleitung (fiktiv) |
| **Beteiligte** | Servicecenter, Produkt/Flug, Entwicklerteam, externer Flugdaten-Partner |
| **Zeitraum** | Demonstrationsprojekt, Dezember 2026 |
| **Status** | Prototyp v0.3.0 abgeschlossen, bereit für Pilot |

> Hinweis: Dies ist ein **Demonstrationsprojekt** mit erfundenen Daten. Es zeigt, wie ich ein touristisches
> IT-Projekt von der Idee bis zum Betrieb strukturiere. Es besteht keine Verbindung zu realen Systemen.

## 1. Ausgangslage

Fluggesellschaften ändern Flugpläne laufend. Bei einem dynamischen Reiseveranstalter betrifft eine einzige
Änderung schnell viele Buchungen über mehrere Marken. Heute (angenommen) prüft das Servicecenter Änderungen
manuell. Folgen:

- Kunden erfahren spät oder gar nicht von Änderungen → Beschwerden, schlechte Bewertungen
- hoher manueller Aufwand im Service, besonders in der Hochsaison
- erhebliche Änderungen (mit möglichem Rücktrittsrecht der Kunden) werden nicht priorisiert

## 2. Ziele (SMART)

| Nr. | Ziel | Messgröße |
|---|---|---|
| Z1 | Jede Partner-Meldung wird automatisch allen betroffenen Buchungen zugeordnet | 100 % Zuordnung bei exakter Übereinstimmung Flugnummer + Abflugzeit |
| Z2 | Kunden werden schneller informiert | Entwurf liegt < 1 Min. nach Meldung vor; Freigabe erheblicher Änderungen innerhalb 4 Std. (SLA) |
| Z3 | Service wird entlastet | Bearbeitungszeit je Fall von ca. 10 Min. auf < 2 Min. (Prüfen + Freigeben) |
| Z4 | Keine unkontrollierte Kundenkommunikation | 0 automatisch versendete Nachrichten ohne Freigabe |

## 3. Umfang

**Im Projekt:**
- Schnittstelle für Flugplanänderungen des Partners (REST, idempotent)
- Zuordnung zu Buchungen und Einstufung (gering / relevant / erheblich)
- Entwurf der Kundeninformation (Vorlage, optional KI-gestützt)
- Freigabe-Workflow im Service-Arbeitsplatz
- Betriebsfähigkeit: Health-Check, Runbook, Support-Anleitung

**Nicht im Projekt (später):**
- E-Mail-Versand und Anbindung an das Buchungssystem
- automatische Umbuchungsvorschläge
- Single Sign-on / Rollenmodell

## 4. Stakeholder

| Stakeholder | Interesse | Einbindung |
|---|---|---|
| Geschäftsleitung | weniger Beschwerden, bessere Bewertungen, Kosten | Lenkungskreis, Meilenstein-Abnahme |
| Servicecenter | weniger manuelle Arbeit, klare Priorisierung | User Stories, Abnahmetest, Schulung |
| Produkt/Flug | korrekte Einstufung, rechtssichere Texte | Schwellenwerte, Textvorlagen |
| Entwicklerteam | saubere Anforderungen, wartbarer Code | Sprint-Planung, Code-Review |
| Flugdaten-Partner (extern, englischsprachig) | stabile, klar dokumentierte Schnittstelle | Schnittstellenvertrag, Abstimmungstermine |
| Datenschutz | Kundendaten nur zweckgebunden | Prüfung vor Pilot |

## 5. Risiken

| Risiko | Wahrsch. | Auswirkung | Maßnahme |
|---|---|---|---|
| Partner liefert unvollständige Daten | mittel | hoch | Validierung (HTTP 422), Abstimmung Datenformat im Schnittstellenvertrag |
| KI formuliert falsche Zusagen | mittel | hoch | Human in the Loop, Prompt verbietet Zusagen, Fallback auf Vorlage |
| Schwellenwerte rechtlich unklar | hoch | mittel | konfigurierbar, Klärung mit Produkt/Recht vor Pilot |
| Doppelte Meldungen | hoch | gering | Idempotenz über `update_id` |
| Service überlastet in Saisonspitzen | mittel | mittel | Sortierung nach Schwere, SLA je Priorität |

## 6. Meilensteine

| Meilenstein | Inhalt | Release | Status |
|---|---|---|---|
| M1 | Fachkonzept + Erkennungslogik | v0.1.0 | ✅ |
| M2 | Partner-API, Entwürfe, Service-Arbeitsplatz | v0.2.0 | ✅ |
| M3 | Betriebsfähigkeit (CI/CD, Runbook, SLA, Support) | v0.3.0 | ✅ |
| M4 | Pilot mit einer Marke (z. B. Fernreisen) | v1.0.0 | geplant |
