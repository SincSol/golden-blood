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
    if len(row["frame_ns"]) != 12 or len(row["dispatch_ns"]) != 12:
        raise ValueError("Incomplete scene")
    for span, call in zip(row["frame_ns"], row["dispatch_ns"]):
        if type(span) is not int or type(call) is not int or not 0 < call <= span:
            raise ValueError("Invalid timing")


def sample(device, lane, path):
    app = APP + "." + lane
    path.unlink(missing_ok=True)
    sim("launch", device, app)
    try:
        for _ in range(120):
            if path.exists():
                row = json.loads(path.read_text())
                validate(row)
                return row
            time.sleep(.25)
        raise RuntimeError("No completed counter turns for " + lane)
    finally:
        sim("terminate", device, app)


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
    result = desktop_pair.compare(pairs)
    print("Simulator summary", json.dumps(result), flush=True)
    desktop_pair.check(result)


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
