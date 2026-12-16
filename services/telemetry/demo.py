"""Run a repeatable, offline delivery experiment."""
from pathlib import Path

from .contract import classify, parse_event, utc_time

ROOT = Path(__file__).resolve().parents[2]


def main():
    seen = {}
    latest = None
    samples = ROOT / "datasets" / "telemetry"
    events = {p.stem: p.read_text(encoding="utf-8") for p in samples.glob("*.json")}
    scenarios = [
        ("climate", "12:00:01"), ("climate", "12:00:02"),
        ("conflict", "12:00:03"), ("invalid", "12:00:04"),
        ("restart", "12:00:11"), ("delayed", "12:00:35"),
    ]
    for name, receipt in scenarios:
        try:
            event = parse_event(events[name])
        except ValueError as error:
            print(f"{name:10} invalid   {error}")
            continue
        result = classify(event, seen)
        measured = utc_time(event["measured_at"])
        received = utc_time(f"2026-12-15T{receipt}Z")
        lag = (received - measured).total_seconds()
        if result == "new" and (latest is None or measured > latest):
            latest = measured
        print(f"{name:10} {result:9} lag={lag:.0f}s latest={latest:%H:%M:%S}")
    print(f"Unique accepted events: {len(seen)}")


if __name__ == "__main__":
    main()
