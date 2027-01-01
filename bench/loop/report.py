"""Validate matched warm observations before considering any speed budget."""
import argparse
import json
import math
import sys
from fractions import Fraction

LIMIT_NS = {"check": 500_000_000, "test": 3_000_000_000,
            "build": 5_000_000_000, "reload": 3_000_000_000}
HOSTS = {"macos", "linux", "windows"}


class InvalidTrace(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise InvalidTrace(message)


def percentile(values, rank=95):
    require(values and 1 <= rank <= 100, "GB740 Missing samples or invalid rank")
    return sorted(values)[math.ceil(len(values) * rank / 100) - 1]


def report(rows):
    require(rows and len(rows) % 4 == 0, "GB741 Expected complete AB/BA pairs")
    require(all(isinstance(row, dict) for row in rows), "GB741 Expected observation objects")
    first = rows[0]
    command = first.get("command")
    require(isinstance(command, str) and command in LIMIT_NS, "GB742 Unknown command")
    require(isinstance(first.get("target"), str) and first["target"] in HOSTS, "GB743 No desktop timer for target")
    for key in ("target", "command", "workload", "compiler"):
        require(all(isinstance(row.get(key), str) and row[key] and row[key] == first[key]
                    for row in rows), f"GB744 Mixed or missing {key}")
    base, attached = [], []
    for offset in range(0, len(rows), 2):
        pair = rows[offset:offset + 2]
        order = ("bare", "attached") if offset % 4 == 0 else ("attached", "bare")
        for row, lane in zip(pair, order):
            require(row.get("pair") == offset // 2 and row.get("lane") == lane,
                    "GB745 Unexpected pair ID or lane order")
            require(row.get("phase") == "warm" and row.get("profile") is False,
                    "GB746 Exclude cold and profiler runs")
            require(row.get("exit") == 0 and row.get("flags") == [],
                    "GB747 Failed, skipped, relinked or incomplete observation")
            ns = row.get("elapsed_ns")
            require(type(ns) is int and ns >= 0, "GB748 Invalid duration")
            require(ns > 0, "GB749 Zero duration is inconclusive")
            if command == "test":
                require(row.get("executed") == 1 and row.get("cached") == 0 and
                        row.get("passed") == 1 and row.get("skipped") == row.get("refused") == 0,
                        "GB750 Expected one executed test")
            (base if lane == "bare" else attached).append(ns)
        require(pair[0].get("revision") and pair[0]["revision"] == pair[1].get("revision"),
                "GB751 Mismatched edit revisions")
    deltas = [b - a for a, b in zip(base, attached)]
    percentages = [Fraction(100 * delta, a) for a, delta in zip(base, deltas)]
    delta = percentile(deltas)
    percent = percentile(percentages)
    ok = percentile(attached) <= LIMIT_NS[command]
    if command == "check":
        ok &= delta <= 100_000_000
    if command == "build":
        ok &= percent <= 10
    return dict(command=command, target=first["target"], pairs=len(base),
                bare_p95_ns=percentile(base), attached_p95_ns=percentile(attached),
                attached_median_ns=percentile(attached, 50), added_p95_ns=delta,
                increase_p95_percent=float(percent), within_budget=ok)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=argparse.FileType("r"))
    args = parser.parse_args()
    try:
        result = report([json.loads(line) for line in args.trace])
    except (InvalidTrace, json.JSONDecodeError) as error:
        print(str(error), file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0 if result["within_budget"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
