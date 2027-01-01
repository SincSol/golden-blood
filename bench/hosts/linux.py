"""Run counters in an isolated Linux CI display. Never save window contents."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import time

from build import HOSTS


def emit(**fields):
    print("COUNTER " + json.dumps(fields, sort_keys=True), flush=True)


def usage(pid):
    path = Path("/proc") / str(pid)
    fields = (path / "stat").read_text().rsplit(")", 1)[1].split()
    return int(fields[11]) + int(fields[12]), int(fields[21]) * os.sysconf("SC_PAGE_SIZE")


def pixels(identifier):
    raw = subprocess.check_output(["xwd", "-silent", "-id", identifier], timeout=5)
    header = struct.unpack(">25I", raw[:100])
    start = header[0] + header[19] * 12
    width, height, stride = header[4], header[5], header[12]
    if header[1] != 7 or header[11] != 32 or len(raw) - start != height * stride:
        raise RuntimeError("Unexpected XWD format")
    return width, height, raw[start:]


def first_frame(proc):
    deadline = time.monotonic() + 45
    while proc.poll() is None and time.monotonic() < deadline:
        match = subprocess.run(["xdotool", "search", "--onlyvisible", "--name", "^Counter$"],
                               capture_output=True, text=True, timeout=5)
        if match.returncode == 0:
            identifier, = match.stdout.splitlines()
            width, height, data = pixels(identifier)
            if width >= 100 and height >= 100 and len(set(data[::4])) >= 4:
                return identifier, width, height
        time.sleep(.02)
    raise RuntimeError(f"Missing visible counter, process status {proc.poll()}")


def observe(proc, start, seconds):
    window, width, height = first_frame(proc)
    emit(visible_upper_ns=time.perf_counter_ns() - start, width=width, height=height)
    subprocess.run(["xdotool", "mousemove", "900", "700"], check=True)
    time.sleep(1)
    before = pixels(window)[2]
    time.sleep(.3)
    if pixels(window)[2] != before:
        raise RuntimeError("Counter unstable before input")
    subprocess.run(["xdotool", "mousemove", "--window", window, str(width // 2), str(height // 2),
                    "click", "1", "mousemove", "900", "700"], check=True)
    time.sleep(1)
    after = pixels(window)[2]
    time.sleep(.3)
    if pixels(window)[2] != after or len(before) != len(after):
        raise RuntimeError("Counter unstable after input")
    changes = sum(a != b for a, b in zip(before, after))
    emit(stable_changed_bytes=changes)
    if changes == 0:
        raise RuntimeError("No visible response to center click")
    ticks, memory = usage(proc.pid)
    begin = time.perf_counter_ns()
    try:
        proc.wait(timeout=seconds)
        raise RuntimeError("Counter exited before idle sample ended")
    except subprocess.TimeoutExpired:
        pass
    elapsed = time.perf_counter_ns() - begin
    final_ticks, final_memory = usage(proc.pid)
    rate = os.sysconf("SC_CLK_TCK")
    emit(elapsed_ns=elapsed, start_rss=memory, end_rss=final_memory, ticks=final_ticks - ticks,
         ticks_per_second=rate, cpu_percent=100e9 * (final_ticks - ticks) / rate / elapsed)


def measure(name, seconds, out):
    revision, version, entry = HOSTS[name]
    root = Path("upstream").resolve()
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip() != revision:
        raise RuntimeError("Unexpected upstream pin")
    compiler = subprocess.check_output(["blood", "--version"], text=True).strip()
    if not compiler.startswith("blood 0.0." + version + " "):
        raise RuntimeError("Unexpected compiler")
    if name == "blood-src":
        entry = "ui.app.baseline.main"
        target = root / "pkg/ui/app/counter.blood"
        with target.open("xb") as dest:
            dest.write(Path("examples/probes/counter.blood").read_bytes())
    else:
        lock = (root / "package.lock").read_bytes()
        subprocess.run(["blood", "pkg", "fetch"], cwd=root, check=True)
        if lock != (root / "package.lock").read_bytes():
            raise RuntimeError("Partner lock changed")
    emit(library=name, entry=entry, pin=revision, compiler=compiler)
    binary = out / "counter"
    for phase in ("fresh", "warm"):
        start = time.perf_counter_ns()
        subprocess.run(["blood", "build", "--dev", "--frozen", entry, "-o", binary],
                       cwd=root, check=True, env=dict(os.environ, BLOOD_CACHE_DIR=str(out / "store"),
                                                     BLOOD_JOBS="1"))
        emit(phase=phase, elapsed_ns=time.perf_counter_ns() - start, size=binary.stat().st_size,
             sha256=hashlib.sha256(binary.read_bytes()).hexdigest())
    if name == "zrowui":
        result = subprocess.run([binary, "--headless"], cwd=root, capture_output=True, text=True, timeout=60)
        print(result.stderr, flush=True)
        print(result.stdout, flush=True)
        result.check_returncode()
        if "counter_demo headless OK" not in result.stdout or "clicks=5" not in result.stdout:
            raise RuntimeError("Expected frame and click evidence")
        return
    start = time.perf_counter_ns()
    proc = subprocess.Popen([binary], cwd=root)
    try:
        observe(proc, start, seconds)
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", choices=HOSTS)
    parser.add_argument("--seconds", type=int, choices=(10, 600), default=10)
    args = parser.parse_args()
    if os.environ.get("GITHUB_ACTIONS") != "true" or not os.environ.get("DISPLAY", "").startswith(":"):
        parser.error("Use only the dedicated Xvfb CI display")
    with tempfile.TemporaryDirectory() as tmp:
        measure(args.host, args.seconds, Path(tmp).resolve())
