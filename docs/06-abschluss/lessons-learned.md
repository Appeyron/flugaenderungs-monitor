# Projektabschluss & Lessons Learned

*ITIL: Continual Improvement. Stand: v0.3.0*

## Zielerreichung (Prototyp)

| Ziel | Ergebnis |
|---|---|
| Z1 Automatische Zuordnung | ✅ umgesetzt, durch Tests abgesichert |
| Z2 Entwurf < 1 Min. | ✅ Verarbeitung im Millisekundenbereich (ohne KI) |
| Z3 Entlastung Service | ⏳ messbar erst im Pilot |
| Z4 Keine ungeprüfte Kommunikation | ✅ Freigabe-Workflow, kein Versand im System |

## Was gut lief

- Fachlogik früh als eigenes, testbares Modul → Schwellenwerte ließen sich per RFC-001 schnell konfigurierbar machen
- KI als optionaler Baustein mit Fallback → Dienst bleibt auch ohne KI nutzbar
- Schnittstellenvertrag vor der Umsetzung → wenig Abstimmungsbedarf mit dem Partner

## Was wir besser machen

- Zeitzonen früher klären: Abflugzeiten in Ortszeit vs. UTC sind die größte Fehlerquelle bei der Zuordnung
- Rechtliche Fragen (erhebliche Änderung) gehören in die Initiierungsphase, nicht in die Umsetzung

## Verbesserungsvorschläge (Roadmap)

| Version | Inhalt |
|---|---|
| v0.4.0 | API-Key-Authentifizierung für den Partner, PostgreSQL |
| v0.5.0 | Mailversand nach Freigabe, englische Textvorlagen |
| v1.0.0 | Pilot mit einer Marke, Kennzahlen-Bericht für Geschäftsleitung |
| später | Umbuchungsvorschläge, Ankunftszeiten, Bewertung der KI-Texte durch Service |
