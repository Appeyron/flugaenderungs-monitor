# Service-Level-Vereinbarung (Entwurf)

*ITIL: Service Level Management. Interne Vereinbarung zwischen IT und Servicecenter.*

## Servicebeschreibung

Der Flugänderungs-Monitor nimmt Flugplanänderungen des Partners entgegen, ordnet sie Buchungen zu und stellt
dem Servicecenter freigabefähige Textentwürfe bereit.

## Servicezeiten

| | |
|---|---|
| Betriebszeit | 24/7 (Annahme von Partner-Meldungen) |
| Supportzeit | Mo–Fr 08:00–18:00, Sa 09:00–14:00 (Saison) |
| Ziel-Verfügbarkeit | 99,5 % pro Monat (gemessen über `/health`) |

## Fachliche Service-Level

| Kennzahl | Ziel |
|---|---|
| Entwurf liegt nach Eingang der Meldung vor | < 1 Minute |
| Freigabe **erheblicher** Änderungen durch Service | innerhalb 4 Std. (Supportzeit) |
| Freigabe **relevanter** Änderungen | innerhalb 1 Arbeitstag |
| Geringe Änderungen | optional, Sammelbearbeitung |

## Störungen: Reaktions- und Lösungszeiten

| Priorität | Beispiel | Reaktion | Wiederherstellung |
|---|---|---|---|
| P1 | Dienst ausgefallen, `/health` = 503 | 30 Min. | 4 Std. |
| P2 | KI-Entwürfe fallen aus (Vorlage greift) | 4 Std. | 2 Arbeitstage |
| P3 | Darstellungsfehler | 2 Arbeitstage | nächstes Release |

## Berichtswesen

Monatlicher Kurzbericht an Servicecenter-Leitung: Verfügbarkeit, Anzahl Meldungen/Entwürfe,
durchschnittliche Freigabezeit, Störungen und Verbesserungen.
