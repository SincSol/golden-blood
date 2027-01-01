"""Check only the staged counter on a disposable CI display."""
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "bench/hosts"))
from linux import first_frame, observe

if os.environ.get("GITHUB_ACTIONS") != "true" or not os.environ.get("DISPLAY", "").startswith(":"):
    raise SystemExit("Requires isolated CI display")
root = Path(sys.argv[1]).resolve()
with subprocess.Popen(["openbox", "--sm-disable"]) as wm:
    try:
        start = time.perf_counter_ns()
        with subprocess.Popen([root / "demo"], cwd=root) as proc:
            try:
                observe(proc, start, 2)
                window, _, _ = first_frame(proc)
                subprocess.run(["wmctrl", "-i", "-c", window], timeout=5, check=True)
                if proc.wait(timeout=15) != 0:
                    raise RuntimeError("Unclean close")
            finally:
                if proc.poll() is None:
                    proc.kill()
    finally:
        wm.terminate()
