"""Observe only the installed, disposable API 35 comparison packages."""
import json
import time

from observe import adb, sample


def snapshot(package, pid, page):
    if not pid.isdecimal() or pid != adb("shell", "pidof", package):
        raise ValueError("Process changed during observation")
    activity = adb("shell", "dumpsys", "activity", "activities")
    if not any("topResumedActivity=" in row and package + "/" in row for row in activity.splitlines()):
        raise ValueError("Lost foreground activity")
    stat = adb("shell", "cat", "/proc/" + pid + "/stat").rsplit(")", 1)[1].split()
    return int(stat[19]), dict(cpu_ticks=int(stat[11]) + int(stat[12]), rss=int(stat[21]) * page)


def measure(lane):
    package = "org.goldenblood.probe.nativehost." + lane
    page = int(adb("shell", "getconf", "PAGESIZE"))
    rate = int(adb("shell", "getconf", "CLK_TCK"))
    try:
        sample(lane)  # Require the complete 13-frame scene before waiting.
        pid = adb("shell", "pidof", package)
        time.sleep(10)
        identity, before = snapshot(package, pid, page)
        start = time.monotonic_ns()
        time.sleep(600)
        elapsed = time.monotonic_ns() - start
        last, after = snapshot(package, pid, page)
        if identity != last or after["cpu_ticks"] < before["cpu_ticks"] or elapsed < 600_000_000_000:
            raise ValueError("Missing continuous 600-second sample")
        if min(page, rate, before["rss"], after["rss"]) <= 0:
            raise ValueError("Missing Android memory or clock units")
        print(json.dumps(dict(lane=lane, ticks_per_second=rate, elapsed_ns=elapsed, before=before,
                              after=after)), flush=True)
    finally:
        adb("shell", "am", "force-stop", package)


if __name__ == "__main__":
    if (adb("emu", "avd", "name").splitlines()[0] != "GoldenBlood_API35"
            or adb("shell", "getprop", "ro.build.version.sdk") != "35"):
        raise SystemExit("Expected the dedicated API 35 AVD")
    for name in ("bare", "attached"):
        measure(name)
