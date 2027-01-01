"""Compare a fixed Blood --bin profile to a reviewed, read-only reference."""
import json
from pathlib import Path
import sys

FIELDS = ("insns", "heap_allocs", "buffer_copies")
CHECKSUM = 5_000_050_000


def verify(base, run):
    if base["schema"] != "blood.profile.receipt.v2" or run["schema"] != "blood.profile.v1":
        raise ValueError("Unknown receipt format")
    target, summary = run["target"], run["summary"]
    if any(not base[k] or base[k] != target[k] for k in ("cpu", "triple", "build_mode")):
        raise ValueError("Incompatible profile target")
    if base["build_mode"] != "bin" or base["args"] or base["failure"] or base["checksum"] != CHECKSUM:
        raise ValueError("Unexpected baseline workload")
    if not run["compare"]["checksum_ok"] or summary["runs"] != base["runs"] or base["runs"] < 6:
        raise ValueError("Mismatched series")
    for record in (base, summary):
        if len(record["run_results"]) != base["runs"] or any(
                r["checksum"] != CHECKSUM or r["exit_code"] != 0 or r["signal"] is not None
                for r in record["run_results"]):
            raise ValueError("Invalid dispatch result")
        if any(type(record[k]) is not int or record[k] < 0 for k in FIELDS) or not record["insns"]:
            raise ValueError("Missing hardware or allocation counter")
    regressions = [key for key in FIELDS if summary[key] > base[key]]
    if regressions:
        return 1, regressions
    stable = (run["compare"]["verdict"] == "NOISE" and
              run["compare"].get("note") == "within noise (no decisive win or regression)")
    if (not run["ok"] or run["exit_code"] or run["failure"] or summary["load_elevated"] is not False
            or not base["cpu_count"] or base["loadavg_1m"] > base["cpu_count"] / 2
            or (not stable and run["compare"]["verdict"] != "FASTER")):
        raise ValueError("No conclusive profile verdict")
    return 0, []


def main(base, run):
    try:
        status, regressions = verify(json.loads(base.read_text()), json.loads(run.read_text()))
        print(json.dumps(dict(regressions=regressions, baseline=base.resolve().as_uri(), trace=run.resolve().as_uri())))
        return status
    except (ValueError, OSError, KeyError, TypeError) as error:
        print("GB762", error)
        return 2


if __name__ == "__main__":
    raise SystemExit(main(*(Path(path) for path in sys.argv[1:])))
