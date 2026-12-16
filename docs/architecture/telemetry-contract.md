# Telemetry contract v1

One JSON event represents one sample from one station. Simulated and physical devices share the format. See the [Climate sample](../../datasets/telemetry/climate.json).

## Required fields

| Field | Rule |
|---|---|
| schema_version | Integer 1 |
| source | simulator or physical |
| station | climate, soil or power |
| device_id | Stable lowercase identifier, 1–63 characters. Start with a letter or digit. Underscores and hyphens are allowed after the first character. |
| boot_id | New lowercase UUID at each startup. Keep it across network reconnects. |
| sequence | Integer from 0 to 2^63 − 1. Increment for each new sample within the session. Retries reuse the original event. |
| measured_at | Sensor time in UTC, YYYY-MM-DDTHH:MM:SSZ |
| readings | Nonempty object containing one or more channels from the selected station |

Each channel has value, unit and quality. Use a finite number with quality ok. For a failed reading use null with quality error and keep the unit. Omit channels that this device does not provide. Unknown fields, repeated keys or invalid channels reject the entire event.

| Station | Channels and units |
|---|---|
| climate | temperature (degC), humidity (%, 0–100), illuminance (lx, nonnegative) |
| soil | temperature (degC), moisture_1 and moisture_2 (relative_pct, 0–100) |
| power | voltage (V), current (A), power (W) |

Soil indices assume individual calibration. Raw ADC values and calibration metadata belong in a future extension. For power, device_id identifies the monitored station. Operational alert thresholds are independent of format validation.

## Ingestion

Use (source, station, device_id, boot_id, sequence) as the event key. Append the channel name for per-reading database uniqueness. The receiver adds received_at in UTC separately. Keep replay runs isolated from live history.

An identical parsed event with an existing key is a duplicate. Different contents under the same key are a conflict. Keep the first event and report the conflict. A late new event is eligible for history. For live monitoring track the newest valid measurement per source, station, device and channel. A failed reading cannot refresh that channel.

## Offline verification

Run from the repository root with Python 3.12 or 3.14. Only the standard library is needed.

    python3 -m services.telemetry.demo
    python3 -m unittest discover -s tests/unit -p 'test_telemetry.py' -v

| Delivery | Expected result |
|---|---|
| climate.json | First event accepted |
| Same payload again | Duplicate ignored |
| conflict.json | Conflict, first event preserved |
| invalid.json | Humidity out of range, event rejected |
| restart.json | New session, sequence zero accepted |
| delayed.json | New event arrives 30 seconds late, latest time stays at 12:00:10 UTC |

The demo uses a finite in-memory dictionary and a single Climate stream. It simulates receipt times. It does not implement a persistent ingestion service. The test suite also covers [Soil](../../datasets/telemetry/soil.json) and [Power](../../datasets/telemetry/power.json).
