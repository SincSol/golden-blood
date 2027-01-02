"""Run the unsigned scene test on a new, isolated Simulator device."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

APP = "org.goldenblood.sceneprobe"


def sim(*args, timeout=120):
    print(f"simctl {args[0]}", flush=True)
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


def diagnose(pid):
    # Never dump crash logs or simulator contents into a public build log.
    try:
        os.kill(pid, 0)
        print("The counter process was still present", flush=True)
    except ProcessLookupError:
        print("The counter process exited", flush=True)
    if os.environ.get("GOLDEN_RUNNER") != "github-hosted":
        return
    folder = Path.home() / "Library/Logs/DiagnosticReports"
    for report in folder.glob("GBProbe-*.ips"):
        try:
            raw = report.read_text()
            _, offset = json.JSONDecoder().raw_decode(raw)
            details = json.loads(raw[offset:])
            if details.get("pid") != pid or details.get("procName") != "GBProbe":
                continue
            reason = details.get("termination", {}).get("namespace")
            if reason in ("CODESIGNING", "SIGNAL", "DYLD", "FRONTBOARD", "RUNNINGBOARD"):
                print("Counter termination category", reason, flush=True)
        except (OSError, ValueError, AttributeError):
            continue


def create_device():
    runtimes = json.loads(sim("list", "runtimes", "-j"))["runtimes"]
    ios = [r for r in runtimes if r["isAvailable"] and r["name"].startswith("iOS 26.")]
    if not ios:
        raise RuntimeError("No installed iOS 26 simulator")
    runtime = max(ios, key=lambda r: tuple(map(int, r["version"].split("."))))
    print(runtime["name"], runtime["buildversion"], flush=True)
    return sim("create", "GoldenBloodProbe", "com.apple.CoreSimulator.SimDeviceType.iPhone-16",
                 runtime["identifier"])


def run(app):
    device = create_device()
    pid = None
    try:
        sim("bootstatus", device, "-b", timeout=360)
        sim("install", device, app, timeout=240)
        data = Path(sim("get_app_container", device, APP, "data"))
        log = data / "Documents/scene.log"
        first = sim("launch", device, APP)
        name, _, number = first.rpartition(": ")
        if name != APP or not number.isdecimal() or int(number) <= 1:
            raise RuntimeError("Missing counter PID")
        pid = int(number)
        expected = ["GBProbe " + s for s in ("entry", "connecting", "visible", "observing", "active 1")]
        check(log, expected)
        sim("launch", device, "com.apple.Preferences")
        expected.append("GBProbe background")
        check(log, expected)
        if first != sim("launch", device, APP):
            raise RuntimeError("The scene process restarted")
        expected.append("GBProbe restored 1 stale-rejected 2")
        check(log, expected)
    except (RuntimeError, subprocess.SubprocessError):
        if pid is not None:
            diagnose(pid)
        raise
    finally:
        subprocess.run(["xcrun", "simctl", "shutdown", device], timeout=60)
        sim("delete", device)


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
