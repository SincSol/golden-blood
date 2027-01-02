"""Run the unsigned scene test on a new, isolated Simulator device."""
import json
from pathlib import Path
import subprocess
import sys
import time

APP = "org.goldenblood.sceneprobe"


def sim(*args, timeout=60):
    return subprocess.check_output(["xcrun", "simctl", *args], text=True, timeout=timeout).strip()


def check(log, expected):
    markers = []
    for _ in range(60):
        if log.exists():
            markers = [s for s in log.read_text(errors="replace").splitlines() if s.startswith("GBProbe ")]
            if markers == expected:
                print(markers[-1], flush=True)
                return
            if markers != expected[:len(markers)]:
                raise RuntimeError("Out-of-order lifecycle callback")
        time.sleep(0.5)
    raise RuntimeError(f"Missing {expected[-1]} after {len(markers)} confirmed markers")


def run(app):
    runtimes = json.loads(sim("list", "runtimes", "-j"))["runtimes"]
    ios = [r for r in runtimes if r["isAvailable"] and r["name"].startswith("iOS 26.")]
    if not ios:
        raise RuntimeError("No installed iOS 26 simulator")
    runtime = max(ios, key=lambda r: tuple(map(int, r["version"].split("."))))
    print(runtime["name"], runtime["buildversion"], flush=True)
    device = sim("create", "GoldenBloodProbe", "com.apple.CoreSimulator.SimDeviceType.iPhone-16",
                 runtime["identifier"])
    try:
        sim("bootstatus", device, "-b", timeout=240)
        sim("install", device, app)
        data = Path(sim("get_app_container", device, APP, "data"))
        log = data / "Documents/scene.log"
        first = sim("launch", device, APP)
        expected = ["GBProbe " + s for s in ("entry", "connecting", "visible", "observing", "active 1")]
        check(log, expected)
        sim("launch", device, "com.apple.Preferences")
        expected.append("GBProbe background")
        check(log, expected)
        if first != sim("launch", device, APP):
            raise RuntimeError("The scene process restarted")
        expected.append("GBProbe restored 1 stale-rejected 2")
        check(log, expected)
    finally:
        subprocess.run(["xcrun", "simctl", "shutdown", device], timeout=60)
        sim("delete", device)


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
