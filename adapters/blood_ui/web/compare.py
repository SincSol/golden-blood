"""Check paired browser startup, frame pacing and isolated completion delivery."""
import math
import statistics


def p95(values):
    if len(values) != 20 or any(not math.isfinite(x) or x <= 0 for x in values):
        raise ValueError("Expected 20 finite positive observations")
    return sorted(values)[18]


def compare(pairs, batches):
    if len(pairs) != 20:
        raise ValueError("Incomplete browser pairs")
    paint = {}
    gaps = {}
    for lane in ("bare", "attached"):
        rows = [pair[lane] for pair in pairs]
        paint[lane] = p95([row["paint"] for row in rows])
        gaps[lane] = []
        for row in rows:
            stamps = row["stamps"]
            if row["lane"] != lane or "Count 12" not in row["text"] or len(stamps) != 13:
                raise ValueError("Wrong scene")
            for a, b in zip(stamps, stamps[1:]):
                if not math.isfinite(b - a) or b <= a:
                    raise ValueError("Invalid animation timestamp")
                gaps[lane].append(b - a)
    period = statistics.median(gaps["bare"])
    if not 4 <= period <= 34:
        raise ValueError("Unusable reference cadence")
    skips = {lane: sum(max(0, math.floor(gap / period + .5) - 1) for gap in values)
             for lane, values in gaps.items()}
    return dict(paint_ms=paint, added_ms=round(paint["attached"] - paint["bare"], 6),
                completion_us=p95(batches) * 1000 / 10000, period_ms=period,
                skipped_intervals=skips, extra_intervals=skips["attached"] - skips["bare"])


def check(report):
    if report["added_ms"] > 20 or report["completion_us"] > 10 or report["extra_intervals"] > 0:
        raise RuntimeError("Browser timing budget exceeded")
