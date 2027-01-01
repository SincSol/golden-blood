"""Observe two blocked child processes without waking them. No app timers."""
import argparse
import ctypes
import json
import os
from pathlib import Path
import select
import struct
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]


def snapshot(proc):
    if proc.poll() is not None:
        raise RuntimeError("Probe exited before release")
    if sys.platform == "darwin":
        # PROC_PIDTASKINFO, struct proc_taskinfo in sys/proc_info.h
        buf = ctypes.create_string_buffer(96)
        api = ctypes.CDLL("/usr/lib/libproc.dylib")
        if api.proc_pidinfo(proc.pid, 4, 0, buf, len(buf)) != len(buf):
            raise RuntimeError("Missing task counters")
        data = struct.unpack("6Q12i", buf)
        return dict(rss=data[1], cpu_units=data[2] + data[3], switches=data[14],
                    threads=data[15], running=data[16])
    root = Path("/proc") / str(proc.pid)
    stat = (root / "stat").read_text().rsplit(")", 1)[1].split()
    tasks = list((root / "task").iterdir())
    if len(tasks) != int(stat[17]):
        raise RuntimeError("Unstable thread count")
    switches = running = 0
    for task in tasks:
        status = dict(line.split(":", 1) for line in (task / "status").read_text().splitlines())
        switches += int(status["voluntary_ctxt_switches"]) + int(status["nonvoluntary_ctxt_switches"])
        running += status["State"].strip().startswith("R")
    return dict(rss=int(stat[21]) * os.sysconf("SC_PAGE_SIZE"),
                cpu_units=int(stat[11]) + int(stat[12]), switches=switches,
                threads=len(tasks), running=running)


def exchange(proc, message):
    if not select.select([proc.stdout], [], [], 30)[0] or proc.stdout.readline() != message:
        raise RuntimeError("Missing probe handshake")


def release(proc):
    proc.stdin.write(b"x")
    proc.stdin.flush()


def observe(folder, seconds):
    children = {}
    try:
        for name in ("bare", "burst"):
            children[name] = subprocess.Popen([folder / name], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            exchange(children[name], b"ready\n")
        before = {k: snapshot(p) for k, p in children.items()}
        for proc in children.values():
            release(proc)
        for proc in children.values():
            exchange(proc, b"joined\n")
        time.sleep(8)
        start = {k: snapshot(p) for k, p in children.items()}
        clock = time.monotonic_ns()
        print(json.dumps(dict(before=before, settled=start)), flush=True)
        if seconds > 600:
            time.sleep(600)
            checkpoint = {k: snapshot(p) for k, p in children.items()}
            print(json.dumps(dict(checkpoint=checkpoint, elapsed_ns=time.monotonic_ns() - clock)), flush=True)
            time.sleep(seconds - 600)
        else:
            time.sleep(seconds)
        elapsed = time.monotonic_ns() - clock
        end = {k: snapshot(p) for k, p in children.items()}
        for proc in children.values():
            release(proc)
            if proc.wait(timeout=10):
                raise RuntimeError("Failed retained capacity or workload check")
        print(json.dumps(dict(end=end, elapsed_ns=elapsed)), flush=True)
        return before, start, end
    finally:
        for proc in children.values():
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            proc.stdin.close()
            proc.stdout.close()


def violations(before, start, end, sizes):
    errors = []
    if sizes["burst"] - sizes["bare"] > 2_000_000:
        errors.append("stripped size")
    for sample in (start, end):
        if sample["burst"]["rss"] - sample["bare"]["rss"] > 5_000_000:
            errors.append("RSS")
        if sample["burst"]["threads"] != before["burst"]["threads"] or sample["burst"]["running"]:
            errors.append("retained or active workers")
    for metric in ("switches", "cpu_units"):
        if end["burst"][metric] != start["burst"][metric]:
            errors.append(metric)
    if end["burst"]["rss"] > start["burst"]["rss"]:
        errors.append("RSS growth")
    return sorted(set(errors))


def run(seconds):
    if sys.platform not in ("darwin", "linux"):
        raise SystemExit("Requires macOS or Linux process counters")
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        sizes = {}
        for lane in ("bare", "burst"):
            binary = folder / lane
            subprocess.run(["blood", "build", "--dev", "--frozen", lane + "_probe.main",
                            "-o", binary], cwd=ROOT, check=True)
            # Measure a copy. Never modify or sign the executable used for observations.
            stripped = folder / (lane + ".stripped")
            subprocess.run(["strip", "-o", stripped, binary], check=True)
            sizes[lane] = stripped.stat().st_size
        print(json.dumps(dict(platform=sys.platform, stripped_dev_bytes=sizes,
                              cpu_unit="mach ticks" if sys.platform == "darwin" else "clock ticks")), flush=True)
        errors = violations(*observe(folder, seconds), sizes)
        print(json.dumps(dict(observed_violations=errors, short_run=seconds < 28800)))
        if "retained or active workers" in errors or (seconds >= 600 and errors):
            raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=int, choices=(5, 600, 28800), default=5)
    run(parser.parse_args().seconds)
