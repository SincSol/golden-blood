"""Observe only unsigned counter processes on a fresh hosted iOS Simulator."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from desktop_idle import mac_counters

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bench/hosts/ios"))
from activate import APP, create_device, sim
from counter import build
from timing import check, compare, stage_report, startup, validate


def replay():
    record = json.loads((ROOT / "bench/results/ios/phase.json").read_text())
    pairs = record["pairs"]
    for index, pair in enumerate(pairs):
        expected = ["attached", "bare"] if index % 2 else ["bare", "attached"]
        if list(pair) != expected:
            raise ValueError("Changed simulator launch order")
    result = compare(pairs)
    if result != record["summary"] or stage_report(pairs) != record["phases"]:
        raise ValueError("Simulator report changed")
    check(result)
    print("Replayed iOS timing", result)


class CounterProcess:
    def __init__(self, app, launch):
        name, _, raw = launch.rpartition(": ")
        if name != app or not raw.isdecimal() or int(raw) <= 1:
            raise ValueError("Expected this counter's launch receipt")
        self.pid = int(raw)
        self.start = self.identity()

    def identity(self):
        parts = subprocess.check_output(["ps", "-p", str(self.pid), "-o", "lstart=", "-o", "comm="],
                                        text=True, timeout=10).strip().split(maxsplit=5)
        if len(parts) != 6 or Path(parts[-1]).name != "GBProbe":
            raise ValueError("Lost the simulator counter process")
        return parts[:5]

    def poll(self):
        return None if self.identity() == self.start else 1


def verify_idle(row):
    if row["elapsed_ns"] < 600_000_000_000 or row["executable_bytes"] <= 0:
        raise ValueError("Incomplete simulator observation")
    before, after = row["before"], row["after"]
    if min(before["rss"], after["rss"]) <= 0:
        raise ValueError("Missing process RSS")
    for field in ("cpu_ticks", "interrupt_wakes", "package_wakes"):
        if not 0 <= before[field] <= after[field]:
            raise ValueError("Process counters reset")


def observe(device, lane, bundle):
    app = APP + "." + lane
    sim("install", device, bundle, timeout=240)
    root = Path(sim("get_app_container", device, app, "data"))
    receipt = root / "Documents/turns.json"
    if receipt.exists():
        raise RuntimeError("Expected a new installation")
    launched = sim("launch", device, app)
    try:
        process = CounterProcess(app, launched)
        for _ in range(120):
            if receipt.exists():
                break
            time.sleep(.25)
        turns = json.loads(receipt.read_text())
        validate(turns)
        startup(turns)
        time.sleep(10)
        before = mac_counters(process)
        start = time.monotonic_ns()
        time.sleep(600)
        elapsed = time.monotonic_ns() - start
        after = mac_counters(process)
        if process.poll() is not None or json.loads(receipt.read_text()) != turns:
            raise ValueError("Counter process changed")
        row = dict(lane=lane, executable_bytes=(bundle / "GBProbe").stat().st_size,
                   before=before, after=after, elapsed_ns=elapsed)
        verify_idle(row)
        print("Simulator idle", json.dumps(row), flush=True)
    finally:
        sim("terminate", device, app)


def run(source):
    if os.environ.get("GOLDEN_RUNNER") != "github-hosted" or sys.platform != "darwin":
        raise SystemExit("Only run on an isolated hosted Mac")
    with tempfile.TemporaryDirectory() as directory:
        apps = {key: Path(directory) / (key + ".app") for key in ("bare", "attached")}
        for lane, app in apps.items():
            build(source, app, lane)
        device = create_device()
        try:
            sim("bootstatus", device, "-b", timeout=360)
            for lane, bundle in apps.items():
                observe(device, lane, bundle)
        finally:
            try:
                sim("shutdown", device)
            finally:
                sim("delete", device)


if __name__ == "__main__":
    replay()
    if len(sys.argv) == 2:
        run(Path(sys.argv[1]).resolve())
