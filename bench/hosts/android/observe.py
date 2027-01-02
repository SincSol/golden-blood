"""Measure preinstalled test packages on the dedicated API 35 emulator only."""
import json
import re
import subprocess
import time


def adb(*args):
    return subprocess.check_output(["adb", "-s", "emulator-5580", *args],
                                   text=True, timeout=30).strip()


def sample(lane):
    package = "org.goldenblood.probe.nativehost." + lane
    component = package + "/android.app.NativeActivity"
    adb("shell", "am", "force-stop", package)
    launch = adb("shell", "am", "start", "-S", "-W", "-n", component)
    if "LaunchState: COLD" not in launch or "Status: ok" not in launch:
        raise ValueError("Expected a cold launch")
    first = int(re.search(r"TotalTime: (\d+)", launch)[1])
    time.sleep(1)
    pid = adb("shell", "pidof", package)
    logs = adb("shell", "logcat", "--pid=" + pid, "-d", "-s", "GBPair:I", "-v", "raw")
    rows = [list(map(int, line.split())) for line in logs.splitlines() if line and line[0].isdigit()]
    if [r[0] for r in rows] != list(range(12)):
        raise ValueError("Expected twelve increments")
    layers = adb("shell", "dumpsys", "SurfaceFlinger", "--list")
    layer, = re.findall(r"RequestedLayerState\{(" + re.escape(component) + r"#\d+)", layers)
    lines = adb("shell", "dumpsys SurfaceFlinger --latency '" + layer + "'").splitlines()
    actual = [int(line.split()[1]) for line in lines[1:]]
    times = [t for t in actual if 0 < t < 2**63 - 1]
    if len(times) != 13:
        raise ValueError("Expected thirteen presented frames")
    return dict(first_ms=first, vsync_ns=int(lines[0]), frame_ns=[r[1] for r in rows],
                dispatch_ns=[r[2] for r in rows], present_ns=[t - times[0] for t in times])


if __name__ == "__main__":
    if (adb("emu", "avd", "name").splitlines()[0] != "GoldenBlood_API35"
            or adb("shell", "getprop", "ro.build.version.sdk") != "35"):
        raise SystemExit("Expected the dedicated API 35 AVD")
    for index in range(21):
        order = ("bare", "attached") if index % 2 else ("attached", "bare")
        print(json.dumps({name: sample(name) for name in order}), flush=True)
