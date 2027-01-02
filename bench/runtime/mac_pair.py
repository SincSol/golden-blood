"""Sample only disposable Golden Blood child processes in a graphical Mac session."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from linux_pair import prepare
from workers import snapshot


def visible(proc):
    if proc.poll() is not None:
        raise RuntimeError("Counter exited before the visibility check")
    subprocess.run(["xcrun", "swift", Path(__file__).with_name("visible.swift"), str(proc.pid)],
                   check=True, timeout=45)


def sample(root, pair, seconds):
    binary = root / "demo"
    with subprocess.Popen([binary], cwd=root) as proc:
        try:
            time.sleep(2)
            visible(proc)
            time.sleep(1)
            start = snapshot(proc)
            then = time.monotonic_ns()
            time.sleep(seconds)
            elapsed = time.monotonic_ns() - then
            end = snapshot(proc)
            visible(proc)
            return dict(pair=pair, lane=root.name, idle_ns=elapsed, dev_bytes=binary.stat().st_size,
                        start=start, end=end)
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def observe(base):
    for pair in range(-1, 4):
        order = ("bare", "attached") if pair % 2 == 0 else ("attached", "bare")
        for lane in order:
            row = sample(base / lane, pair, 1 if pair < 0 else 5)
            if pair >= 0:
                print(json.dumps(row, sort_keys=True), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cli", type=Path)
    parser.add_argument("--live", action="store_true", help="Show ten disposable counter windows in sequence")
    args = parser.parse_args()
    if sys.platform != "darwin" or not args.live:
        parser.error("Use --live in a graphical macOS session")
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        prepare(base, args.cli.resolve(), "macos")
        observe(base)
