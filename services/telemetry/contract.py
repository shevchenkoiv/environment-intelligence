"""Validate EDL v1 telemetry without network or database access."""

import json
import math
import re
from datetime import datetime
from uuid import UUID

FIELDS = {
    "schema_version", "source", "station", "device_id",
    "boot_id", "sequence", "measured_at", "readings",
}
# Each channel defines its unit and inclusive bounds. None means unbounded.
CHANNELS = {
    "climate": {
        "temperature": ("degC", -273.15, None),
        "humidity": ("%", 0, 100),
        "illuminance": ("lx", 0, None),
    },
    "soil": {
        "temperature": ("degC", -273.15, None),
        "moisture_1": ("relative_pct", 0, 100),
        "moisture_2": ("relative_pct", 0, 100),
    },
    "power": {
        "voltage": ("V", None, None),
        "current": ("A", None, None),
        "power": ("W", None, None),
    },
}


def unique_fields(pairs):
    """Reject repeated keys instead of silently losing a reading."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def utc_time(value):
    pattern = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z"
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise ValueError("expected UTC timestamp YYYY-MM-DDTHH:MM:SSZ")
    return datetime.fromisoformat(value)


def validate_reading(station, channel, reading):
    if channel not in CHANNELS[station]:
        raise ValueError(f"unexpected channel: {channel}")
    if not isinstance(reading, dict) or set(reading) != {"value", "unit", "quality"}:
        raise ValueError(f"{channel}: invalid fields")
    unit, low, high = CHANNELS[station][channel]
    if reading["unit"] != unit:
        raise ValueError(f"{channel}: expected {unit}")
    value = reading["value"]
    if reading["quality"] == "error" and value is None:
        return
    if reading["quality"] != "ok" or type(value) not in (int, float):
        raise ValueError(f"{channel}: invalid quality or value")
    if type(value) is float and not math.isfinite(value):
        raise ValueError(f"{channel}: non-finite value")
    if (low is not None and value < low) or (high is not None and value > high):
        raise ValueError(f"{channel}: out of range")


def parse_event(payload):
    event = json.loads(payload, object_pairs_hook=unique_fields)
    if not isinstance(event, dict) or set(event) != FIELDS:
        raise ValueError("unexpected event fields")
    if type(event["schema_version"]) is not int or event["schema_version"] != 1:
        raise ValueError("unsupported schema version")
    if event["source"] not in ("simulator", "physical"):
        raise ValueError("invalid source")
    station = event["station"]
    if not isinstance(station, str) or station not in CHANNELS:
        raise ValueError("unknown station")
    device = event["device_id"]
    if not isinstance(device, str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,62}", device):
        raise ValueError("invalid device_id")
    boot = event["boot_id"]
    if not isinstance(boot, str) or str(UUID(boot)) != boot:
        raise ValueError("expected canonical boot UUID")
    if type(event["sequence"]) is not int or not 0 <= event["sequence"] < 2**63:
        raise ValueError("invalid sequence")
    utc_time(event["measured_at"])
    readings = event["readings"]
    if not isinstance(readings, dict) or not readings:
        raise ValueError("readings must be a non-empty object")
    for channel, reading in readings.items():
        validate_reading(station, channel, reading)
    return event


def event_key(event):
    return tuple(event[field] for field in
                 ("source", "station", "device_id", "boot_id", "sequence"))


def classify(event, seen):
    """Use a caller-owned dictionary for one finite test run."""
    key = event_key(event)
    if key in seen:
        return "duplicate" if seen[key] == event else "conflict"
    seen[key] = event
    return "new"
