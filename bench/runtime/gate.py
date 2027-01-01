"""Fail closed on a missing measurement, a changed test identity or a regression."""
import argparse
import json
from pathlib import Path
import sys

PROFILE = ("instructions", "copies", "allocations")
DELTA = {"first_frame_ns": 20_000_000, "rss_bytes": 5_000_000, "binary_bytes": 2_000_000}
ABSOLUTE = {"idle_wakes": 0, "idle_cpu_ns": 0, "rss_growth_bytes": 0,
            "dispatch_ns": 10_000, "missed_frames": 0}
FLOOR = {"idle_seconds": 600, "soak_seconds": 28800}
IDENTITY = ("host", "toolchain", "driver", "adapter", "scenario", "target")
TARGETS = {"macos", "linux", "windows", "web", "ios", "android"}


def load(path):
    data = json.loads(path.read_text())
    if not isinstance(data, dict) or data.get("schema") != 1:
        raise ValueError("Expected runtime schema 1")
    for field in IDENTITY:
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError(f"Missing {field}")
    if data["target"] not in TARGETS:
        raise ValueError("Unknown target")
    for field in (*PROFILE, *DELTA, *ABSOLUTE, *FLOOR):
        if type(data.get(field)) is not int or data[field] < 0:
            raise ValueError(f"Invalid {field}")
    for field, minimum in FLOOR.items():
        if data[field] < minimum:
            raise ValueError(f"Incomplete {field}")
    if not all(data[field] for field in ("instructions", *DELTA)):
        raise ValueError("Incomplete profile, memory, size or frame")
    return data


def compare(paths):
    baseline, bare, attached = (load(path) for path in paths)
    for key in IDENTITY:
        if baseline[key] != attached[key] or bare[key] != attached[key]:
            raise ValueError(f"Mismatched {key}")
    if [row.get("lane") for row in (baseline, bare, attached)] != ["approved", "bare", "attached"]:
        raise ValueError("Expected ordered approved, bare and attached traces")
    ceilings = {key: baseline[key] for key in PROFILE}
    ceilings.update({key: bare[key] + limit for key, limit in DELTA.items()})
    ceilings.update(ABSOLUTE)
    return [dict(code="GB760", metric=key, observed=attached[key], maximum=limit,
                 trace=paths[2].as_uri(), reference=paths[0 if key in PROFILE else 1].as_uri())
            for key, limit in ceilings.items() if attached[key] > limit]


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("traces", type=Path, nargs=3)
    args = parser.parse_args(argv)
    try:
        failures = compare([p.resolve() for p in args.traces])
    except (OSError, ValueError) as error:
        print(json.dumps(dict(code="GB761", error=str(error))))
        return 2
    print(json.dumps(dict(within_budget=not failures, failures=failures)))
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
