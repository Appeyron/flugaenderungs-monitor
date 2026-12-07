# Interface Agreement – Flight Schedule Change Feed

*Written in English for our external (international) flight data partner.
The machine-readable specification is [`partner-api.openapi.json`](partner-api.openapi.json)
(generated from the running service, also browsable at `/docs`).*

## 1. Purpose

The partner notifies us about schedule changes of flights that are part of our package holidays.
We match each notification against our bookings and inform affected customers.

## 2. Endpoint

| | |
|---|---|
| Method / Path | `POST /api/flight-updates` |
| Format | JSON, UTF-8, timestamps ISO 8601 |
| Response | `202 Accepted` – processed or recognised as duplicate |
| Validation errors | `422 Unprocessable Entity` with field details |

## 3. Payload

| Field | Required | Description |
|---|---|---|
| `update_id` | yes | Unique ID per notification. **Used for idempotency** – resending the same ID is safe. |
| `original_flight_number` | yes | Flight number as originally scheduled, e.g. `DE 2316` |
| `original_departure_time` | yes | Originally scheduled local departure time |
| `new_flight_number` | no | Only if the flight number changes |
| `new_departure_airport` | no | IATA code, only if the airport changes |
| `new_departure_time` | no | New local departure time |
| `cancelled` | no | `true` if the flight is cancelled |
| `reported_at` | yes | Time the change was published by the airline (UTC) |

Example:

```json
{
  "update_id": "PARTNER-2026-12-001",
  "original_flight_number": "DE 2316",
  "original_departure_time": "2027-02-14T21:15:00",
  "new_departure_time": "2027-02-15T03:40:00",
  "reported_at": "2026-12-07T06:00:00Z"
}
```

## 4. Operational agreements

| Topic | Agreement |
|---|---|
| Delivery | Within 15 minutes of the airline publishing the change |
| Retries | On timeout or `5xx`: retry with exponential backoff (1, 5, 15, 60 min) |
| Availability | Our endpoint targets 99.5 % monthly availability |
| Authentication | API key via header (planned for pilot, not part of prototype) |
| Change management | Interface changes are announced 30 days in advance; versioning via `/v2/` path |
| Contacts | Technical and business contacts are exchanged before go-live |

## 5. Open questions for the partner

1. Are departure times delivered in local time of the departure airport (assumed) or UTC?
2. Can a single notification contain multiple changes (e.g. new time **and** new airport)? (supported)
3. Do you provide arrival time changes as well?
