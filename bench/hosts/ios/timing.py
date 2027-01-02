"""Compare host submissions on one disposable iPhone 16 simulator."""
import json
import os
from pathlib import Path
import sys
import tempfile
import time

from activate import APP, create_device, sim
from counter import build

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "runtime"))
import desktop_pair


def validate(row):
    if type(row["first_ns"]) is not int or row["first_ns"] <= 0:
        raise ValueError("Missing first foreground tick")
    if any(not isinstance(row.get(key), list) or len(row[key]) != 12
           for key in ("frame_ns", "dispatch_ns", "callback_ns")):
        raise ValueError("Incomplete scene")
    for span, call, callback in zip(row["frame_ns"], row["dispatch_ns"], row["callback_ns"]):
        if any(type(v) is not int for v in (span, call, callback)) or not 0 < call <= callback <= span:
            raise ValueError("Invalid timing")


def startup(row):
    stages = [row.get(name) for name in ("connect_ns", "opened_ns", "visible_ns",
                                          "activating_ns", "active_ns", "first_ns")]
    if any(type(t) is not int or t <= 0 for t in stages) or stages != sorted(stages):
        raise ValueError("Missing or reversed scene timestamps")


def stage_report(pairs):
    # Keep per-launch differences. Quantiles of separate clocks cannot be subtracted.
    report = {}
    phases = (("owner", "connect_ns", "opened_ns"), ("observe", "activating_ns", "active_ns"))
    for lane in ("bare", "attached"):
        rows = [pair[lane] for pair in pairs]
        if len(rows) != 20:
            raise ValueError("Need all launches for phase costs")
        for row in rows:
            startup(row)
        report[lane] = {name: sorted(row[end] - row[begin] for row in rows)[18]
                        for name, begin, end in phases}
    return report


def sample(device, lane, path):
    app = APP + "." + lane
    path.unlink(missing_ok=True)
    # Give the previous simulator teardown the same quiet interval in both orders.
    time.sleep(1)
    sim("launch", device, app)
    try:
        for _ in range(120):
            if path.exists():
                row = json.loads(path.read_text())
                validate(row)
                startup(row)
                return row
            time.sleep(.25)
        raise RuntimeError("No completed counter turns for " + lane)
    finally:
        sim("terminate", device, app)


def compare(pairs):
    for pair in pairs:
        for lane in ("bare", "attached"):
            validate(pair[lane])
    result = desktop_pair.compare(pairs)
    callbacks = {lane: sorted(v for pair in pairs for v in pair[lane]["callback_ns"])[227]
                 for lane in ("bare", "attached")}
    result.update(callback_p95_ns=callbacks, added_callback_ns=callbacks["attached"] - callbacks["bare"])
    return result


def check(result):
    desktop_pair.check(result)
    if result["added_callback_ns"] > 10_000:
        raise RuntimeError("Excess callback overhead outside typed dispatch")


def measure(device, apps):
    sim("bootstatus", device, "-b", timeout=360)
    outputs = {}
    for lane, app in apps.items():
        sim("install", device, app, timeout=240)
        root = Path(sim("get_app_container", device, APP + "." + lane, "data"))
        outputs[lane] = root / "Documents/turns.json"
    pairs = []
    for index in range(-1, 20):
        order = ("bare", "attached") if index % 2 == 0 else ("attached", "bare")
        pair = {lane: sample(device, lane, outputs[lane]) for lane in order}
        if index >= 0:
            print("Simulator pair", index, json.dumps(pair), flush=True)
            pairs.append(pair)
    result = compare(pairs)
    print("Startup phases p95 ns", json.dumps(stage_report(pairs)), flush=True)
    print("Simulator summary", json.dumps(result), flush=True)
    check(result)


if __name__ == "__main__":
    if os.environ.get("GOLDEN_RUNNER") != "github-hosted":
        raise SystemExit("Use the isolated hosted simulator job")
    with tempfile.TemporaryDirectory() as directory:
        apps = {key: Path(directory) / (key + ".app") for key in ("bare", "attached")}
        for lane, app in apps.items():
            build(Path(sys.argv[1]).resolve(), app, lane)
        device = create_device()
        try:
            measure(device, apps)
        finally:
            try:
                sim("shutdown", device)
            finally:
                sim("delete", device)
