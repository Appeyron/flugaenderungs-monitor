# RFC-001: Schwellenwerte konfigurierbar machen

*Beispiel für einen Änderungsantrag – im Betrieb als GitHub-Issue mit Vorlage „Änderungsantrag (RFC)“.*

| | |
|---|---|
| **Art** | Normal |
| **Antragsteller** | Produkt/Flug |
| **Status** | umgesetzt in v0.3.0 |
| **Freigabe** | Projektleitung, Servicecenter-Leitung |

## Anlass

In v0.1.0 waren die Schwellen für „relevant“ (60 Min.) und „erheblich“ (300 Min.) fest im Code.
Produkt möchte die Werte nach rechtlicher Prüfung anpassen können, ohne auf ein Release warten zu müssen.

## Lösung

Schwellen über Umgebungsvariablen `FAM_MINOR_THRESHOLD_MIN` und `FAM_SIGNIFICANT_THRESHOLD_MIN`.
Künftige Anpassungen der Werte gelten damit als **Standard-Change**.

## Risiko

Niedrigere Schwellen → mehr „erhebliche“ Fälle → mehr Arbeit im Service. Vor Änderung Kapazität prüfen.

## Test

Unit-Test `test_thresholds_are_configurable` deckt die Änderung ab.

## Rückfallplan

Werte in `.env` auf Standard (60/300) zurücksetzen, Dienst neu starten.
