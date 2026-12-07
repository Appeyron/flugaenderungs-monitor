# Arbeiten mit Claude Code und PyCharm unter Ubuntu

Anleitung für die lokale Entwicklung dieses Projekts. Stand: Dezember 2026,
Quelle: offizielle Doku unter <https://code.claude.com/docs/en/setup>.

## 1. Voraussetzungen

- Ubuntu 20.04 oder neuer, mind. 4 GB RAM
- Ein bezahlter Claude-Plan (Pro, Max, Team …) – der kostenlose Plan enthält Claude Code nicht
- Git und Python 3.11+:

```bash
sudo apt update
sudo apt install -y git curl python3 python3-venv python3-pip
```

## 2. Claude Code installieren

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Danach **neues Terminal öffnen** und prüfen:

```bash
claude --version     # zeigt die Versionsnummer
claude doctor        # prüft die Installation
```

Meldet das Terminal `claude: command not found`, fehlt `~/.local/bin` im PATH:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc
```

Claude Code aktualisiert sich bei dieser Installationsart selbst im Hintergrund.

## 3. Projekt holen und einrichten

```bash
cd ~/Projekte            # oder ein anderer Ordner
git clone https://github.com/Appeyron/flugaenderungs-monitor.git
cd flugaenderungs-monitor

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

cp .env.example .env     # optional: OPENAI_API_KEY eintragen
pytest                   # alle Tests sollten grün sein
uvicorn app.main:app --reload
```

Dann im Browser: <http://localhost:8000> → „Beispiel-Flugänderungen einspielen“.
API-Doku: <http://localhost:8000/docs>.

## 4. Claude Code im Projekt starten

```bash
cd ~/Projekte/flugaenderungs-monitor
claude
```

Beim ersten Start öffnet sich der Browser zur Anmeldung mit deinem Claude-Konto.
Claude Code liest automatisch die Datei `CLAUDE.md` mit den Projektregeln.

### Nützliche Befehle in der Sitzung

| Eingabe | Wirkung |
|---|---|
| `/help` | Übersicht aller Befehle |
| `/init` | erstellt/aktualisiert `CLAUDE.md` aus dem Code |
| `/config` | Einstellungen (z. B. Diff-Anzeige in PyCharm) |
| `/ide` | mit PyCharm verbinden (wenn Claude in einem externen Terminal läuft) |
| `/clear` | Gesprächsverlauf leeren, neues Thema |
| `@datei` | Datei gezielt als Kontext angeben, z. B. `@app/detection.py` |
| `Shift+Tab` | Berechtigungsmodus wechseln (fragen ↔ Änderungen automatisch annehmen ↔ Planmodus) |
| `Esc` | laufende Aktion abbrechen |

**Empfehlung:** Mit dem **Planmodus** (`Shift+Tab` bis „plan mode“) beginnen – Claude schlägt erst einen
Plan vor, du gibst ihn frei. Das passt zum Change-Prozess dieses Projekts.

### Beispiel-Aufträge zum Ausprobieren

```text
Erkläre mir die Architektur dieses Projekts anhand von docs/03-umsetzung/architektur.md und dem Code.
```

```text
Setze die Roadmap-Version v0.4.0 um: API-Key-Authentifizierung für den Partner-Endpunkt
über den Header X-API-Key. Mit Tests, .env.example, CHANGELOG und Update des Schnittstellenvertrags.
Arbeite in einem eigenen Branch und zeig mir zuerst den Plan.
```

```text
Lege eine englische Textvorlage an, gesteuert über ein Feld "language" in der Buchung.
```

## 5. PyCharm verbinden

1. PyCharm → **Settings → Plugins → Marketplace** → „Claude Code“ installieren → PyCharm neu starten
2. Projekt öffnen, Interpreter auf `.venv/bin/python` setzen
   (**Settings → Project → Python Interpreter → Add → Existing**)
3. Im **PyCharm-Terminal** `claude` starten → die Verbindung entsteht automatisch
   - Schnellstart: `Ctrl+Esc`
   - Datei-Referenz einfügen: `Alt+Ctrl+K`
   - Änderungen von Claude erscheinen im PyCharm-Diff-Fenster
4. Falls `Esc` Claude nicht abbricht: **Settings → Tools → Terminal** → Haken bei
   „Move focus to the editor with Escape“ entfernen

**Sicherheitshinweis:** In PyCharm lieber im Modus „nachfragen“ arbeiten statt Änderungen automatisch
annehmen zu lassen – sonst kann Claude auch IDE-Konfigurationsdateien ändern.

## 6. Typischer Arbeitsablauf (passend zum Release-Plan)

```bash
git switch -c feature/api-key-auth     # Branch pro Änderung
claude                                 # Änderung mit Claude umsetzen, Plan prüfen
pytest && ruff check .                 # selbst gegenprüfen
git add -A && git commit -m "feat: API-Key-Authentifizierung"
git push -u origin feature/api-key-auth
# → Pull Request auf GitHub, CI läuft, mergen, dann Release-Tag setzen
```
