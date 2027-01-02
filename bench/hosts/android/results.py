"""Replay 20 alternating pairs after one recorded warm-up pair."""
import json
from pathlib import Path


def summarize(records):
    if len(records) != 21:
        raise ValueError("Expected warm-up plus 20 pairs")
    first, late, dispatch = {}, {}, {}
    for lane in ("bare", "attached"):
        times, calls, missed = [], [], 0
        for i, pair in enumerate(records):
            if list(pair) != (["bare", "attached"] if i % 2 else ["attached", "bare"]):
                raise ValueError("Missing or unordered lanes")
            row = pair[lane]
            period, presentations = row["vsync_ns"], row["present_ns"]
            if period != 16_666_666 or row["first_ms"] <= 0 or len(presentations) != 13:
                raise ValueError("Expected 13 presentations at 60 Hz and a cold launch")
            intervals = [b - a for a, b in zip(presentations, presentations[1:])]
            if (presentations[0] != 0 or min(intervals) <= 0 or len(row["frame_ns"]) != 12
                    or min(row["frame_ns"]) <= 0 or len(row["dispatch_ns"]) != 12
                    or min(row["dispatch_ns"]) < 0):
                raise ValueError("Missing or malformed events")
            if i:
                times.append(row["first_ms"])
                calls.extend(row["dispatch_ns"])
                # Convert actual presentation gaps to whole refresh periods.
                missed += sum(max(0, (dt + period // 2) // period - 1) for dt in intervals)
        first[lane] = sorted(times)[18]
        dispatch[lane] = sorted(calls)[227]
        late[lane] = missed
    return dict(first_p95_ms=first, dispatch_p95_ns=dispatch, missed=late)


def check(report):
    first, dispatch, late = report["first_p95_ms"], report["dispatch_p95_ns"], report["missed"]
    if (first["attached"] - first["bare"] > 20 or not 0 < dispatch["attached"] <= 10_000
            or late["attached"] > late["bare"]):
        raise RuntimeError("Android budget exceeded")


if __name__ == "__main__":
    path = Path(__file__).with_name("api35.jsonl")
    report = summarize([json.loads(line) for line in path.read_text().splitlines()])
    print(report)
    check(report)
