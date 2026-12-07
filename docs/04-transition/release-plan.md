# Release- und Einführungsplan

*ITIL: Service Transition – Change, Release & Deployment Management.*

## Versionierung

[Semantic Versioning](https://semver.org/lang/de/): `MAJOR.MINOR.PATCH`

- **PATCH** – Fehlerbehebung ohne Verhaltensänderung
- **MINOR** – neue Funktion, abwärtskompatibel
- **MAJOR** – Änderung der Partner-Schnittstelle oder grundlegender Abläufe

## Ablauf eines Releases

```mermaid
flowchart LR
    A[RFC / Story] --> B[Branch + Pull Request]
    B --> C{CI grün?<br/>Lint · Tests · Smoke}
    C -- nein --> B
    C -- ja --> D[Review + Merge]
    D --> E[CHANGELOG + Version]
    E --> F[Tag vX.Y.Z]
    F --> G[Release-Workflow<br/>GitHub Release + Paket]
    G --> H[Deployment Test → Prod]
    H --> I[Smoke-Test /health<br/>+ Info an Service]
```

1. Änderung beruht auf einer Story oder einem Änderungsantrag (RFC)
2. Umsetzung im Branch, Pull Request mit Checkliste (Definition of Done)
3. CI prüft automatisch: Codequalität, Tests, Start der App
4. Review und Merge nach `main`
5. Version in `app/__init__.py` + `pyproject.toml` erhöhen, CHANGELOG ergänzen
6. Git-Tag `vX.Y.Z` → Release-Workflow prüft Tag == Version, erstellt Release mit Notizen
7. Deployment (Pilot: Testumgebung → Produktion), Smoke-Test, Info an Servicecenter

## Change-Kategorien

| Kategorie | Beispiel | Freigabe |
|---|---|---|
| Standard | Schwellenwert oder Textvorlage anpassen | vorab genehmigt, Info an Service |
| Normal | neue Funktion, neue Marke | Projektleitung + Fachbereich |
| Notfall | Behebung P1-Störung | Projektleitung, nachträgliche Dokumentation |

## Rückfallplan

- Vorheriges Release-Tag erneut deployen (`git checkout vX.Y.Z`)
- Datenbank vor jedem Deployment sichern (`cp data/monitor.db backup/`)
- Konfigurationsänderungen über `.env` sofort rückgängig machbar

## Einführung (Pilot, geplant für v1.0.0)

| Schritt | Inhalt | Verantwortlich |
|---|---|---|
| 1 | Klärung offene Punkte (Recht, Datenschutz) | Projektleitung |
| 2 | Testlauf mit Echtdaten-Kopie einer Marke | Entwicklung + Produkt |
| 3 | Schulung Servicecenter (30 Min., siehe Support-Anleitung) | Projektleitung |
| 4 | Pilot 4 Wochen, tägliche Kurzabstimmung | Service + IT |
| 5 | Auswertung Kennzahlen, Go/No-Go für alle Marken | Geschäftsleitung |
