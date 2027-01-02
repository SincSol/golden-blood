"""Observe two visible generated starters, one at a time, without sending any input."""
import argparse
import ctypes
import hashlib
import json
import os
import shutil
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time

from linux_pair import first_frame, prepare, usage
from mac_pair import visible

LANES = ("bare", "attached")


def mac_counters(process):
    # macOS SDK sys/resource.h, RUSAGE_INFO_V0. Discard UUID and absolute times.
    if process.poll() is not None:
        raise RuntimeError("Counter exited during observation")
    data = ctypes.create_string_buffer(96)
    lib = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
    if lib.proc_pid_rusage(process.pid, 0, data) != 0:
        raise OSError(ctypes.get_errno(), "proc_pid_rusage failed")
    user, system, idle, interrupts, _, _, rss, footprint, _, _ = struct.unpack("16x10Q", data.raw)
    return dict(cpu_ticks=user + system, package_wakes=idle, interrupt_wakes=interrupts,
                rss=rss, footprint=footprint)


def counters(process):
    if process.poll() is not None:
        raise RuntimeError("Counter exited during observation")
    if sys.platform == "darwin":
        return mac_counters(process)
    if sys.platform == "linux":
        ticks, rss = usage(process.pid)
        return dict(cpu_ticks=ticks, rss=rss, ticks_per_second=os.sysconf("SC_CLK_TCK"))
    # Limit observation to this freshly launched process. Do not enumerate other windows.
    script = ("$ErrorActionPreference='Stop'; $p=Get-Process -Id " + str(process.pid) +
              "; if ($p.MainWindowHandle -eq 0) {throw 'Missing main window'}; "
              "@{cpu_ticks=$p.TotalProcessorTime.Ticks;rss=$p.WorkingSet64;"
              "ticks_per_second=10000000} | ConvertTo-Json -Compress")
    return json.loads(subprocess.check_output(["pwsh", "-NoProfile", "-NonInteractive", "-Command", script],
                                              text=True, timeout=30))


def check_window(process):
    if sys.platform == "darwin":
        visible(process)
    elif sys.platform == "linux":
        first_frame(process)
    else:
        counters(process)


def observe(root, seconds):
    binary = root / "demo"
    if os.name == "nt" and binary.with_suffix(".exe").is_file():
        binary = binary.with_suffix(".exe")
    logic = hashlib.sha256((root / "logic/count.blood").read_bytes()).hexdigest()
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "stripped"
        strip = (shutil.which("llvm-strip") or shutil.which("strip")) if os.name == "nt" else "strip"
        if not strip:
            raise RuntimeError("A target-aware strip tool is required")
        subprocess.run([strip, "-o", copy, binary], check=True)
        size = copy.stat().st_size
    with subprocess.Popen([binary], cwd=root) as process:
        try:
            time.sleep(3)
            check_window(process)
            time.sleep(10)
            before = counters(process)
            then = time.monotonic_ns()
            time.sleep(seconds)
            elapsed = time.monotonic_ns() - then
            after = counters(process)
            check_window(process)
            return dict(target=sys.platform, lane=root.name, logic_sha256=logic, stripped_dev_bytes=size,
                        elapsed_ns=elapsed, before=before, after=after)
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


def run(base, seconds):
    for lane in LANES:
        print(json.dumps(observe(base / lane, seconds), sort_keys=True), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cli", type=Path)
    parser.add_argument("--live", action="store_true", help="Open one disposable counter at a time")
    parser.add_argument("--seconds", type=int, choices=(600, 28800), default=600)
    args = parser.parse_args()
    if not args.live or sys.platform not in ("darwin", "win32", "linux"):
        parser.error("Requires --live on a supported desktop")
    if sys.platform != "darwin" and os.environ.get("GOLDEN_RUNNER") != "github-hosted":
        parser.error("Use an isolated hosted desktop")
    if sys.platform == "linux" and not os.environ.get("DISPLAY", "").startswith(":"):
        parser.error("Use a private Xvfb display")
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        prepare(base, args.cli.resolve(), {"darwin": "macos", "linux": "linux", "win32": "windows"}[sys.platform])
        run(base, args.seconds)
