"""Run from the repository root with python3 -m unittest discover -s tests/unit."""
import json
import unittest
from pathlib import Path

from services.telemetry.contract import classify, event_key, parse_event, utc_time

SAMPLES = Path(__file__).resolve().parents[2] / "datasets" / "telemetry"


def sample(name):
    return (SAMPLES / f"{name}.json").read_text(encoding="utf-8")


class TelemetryTests(unittest.TestCase):
    def setUp(self):
        self.base = parse_event(sample("climate"))

    def test_climate(self):
        self.assertEqual(self.base["readings"]["temperature"]["value"], 23.7)

    def test_duplicate(self):
        seen = {}
        self.assertEqual(classify(self.base, seen), "new")
        self.assertEqual(classify(parse_event(sample("climate")), seen), "duplicate")
        self.assertEqual(len(seen), 1)

    def test_conflict_preserves_first_event(self):
        seen = {}
        classify(self.base, seen)
        self.assertEqual(classify(parse_event(sample("conflict")), seen), "conflict")
        self.assertEqual(seen[event_key(self.base)], self.base)

    def test_restart(self):
        seen = {}
        classify(self.base, seen)
        self.assertEqual(classify(parse_event(sample("restart")), seen), "new")
        self.assertEqual(len(seen), 2)

    def test_invalid_humidity(self):
        with self.assertRaisesRegex(ValueError, "out of range"):
            parse_event(sample("invalid"))

    def test_delayed(self):
        event = parse_event(sample("delayed"))
        lag = utc_time("2026-12-15T12:00:35Z") - utc_time(event["measured_at"])
        self.assertEqual(lag.total_seconds(), 30)
        seen = {}
        classify(parse_event(sample("restart")), seen)
        self.assertEqual(classify(event, seen), "new")
        self.assertEqual(max(e["measured_at"] for e in seen.values()), "2026-12-15T12:00:10Z")

    def test_source_isolation(self):
        physical = parse_event(json.dumps(dict(self.base, source="physical")))
        self.assertNotEqual(event_key(self.base), event_key(physical))

    def test_soil(self):
        channels = parse_event(sample("soil"))["readings"]
        self.assertIsNone(channels["moisture_2"]["value"])
        self.assertEqual(channels["moisture_1"]["value"], 46)

    def test_power(self):
        event = parse_event(sample("power"))
        self.assertNotEqual(event_key(event), event_key(self.base))
        self.assertEqual(event["readings"]["current"]["unit"], "A")

    def test_invalid_metadata(self):
        for field, value in [("schema_version", 2), ("sequence", True),
                             ("sequence", -1), ("source", "unknown"),
                             ("measured_at", "2026-12-15T12:00:00"),
                             ("boot_id", "bad"), ("readings", {})]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                parse_event(json.dumps({**self.base, field: value}))

    def test_invalid_channel(self):
        for change in [{"unit": "F"}, {"value": True}, {"value": None},
                       {"quality": "error"}, {"value": float("nan")}]:
            event = json.loads(sample("climate"))
            event["readings"]["temperature"].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                parse_event(json.dumps(event))

    def test_broken_json(self):
        for payload in ['{"a":1,"a":2}', '{', '[]']:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                parse_event(payload)
