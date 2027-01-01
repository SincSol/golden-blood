"""Exercise only the generated counter inside the dedicated Xvfb CI display."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "bench/hosts"))
from linux import first_frame, pixels


def launch(cli, work):
    dest = work / "app"
    subprocess.run([cli, "new", dest, "--ui", "blood-ui", "--target", "linux"], check=True)
    lock = (dest / "package.lock").read_bytes()
    subprocess.run(["blood", "pkg", "fetch"], cwd=dest, check=True, timeout=90)
    if lock != (dest / "package.lock").read_bytes():
        raise ValueError("Fetch changed the frozen lock")
    proc = subprocess.Popen([cli, "run", "--json"], cwd=dest, stdout=subprocess.PIPE, text=True)
    try:
        deadline = time.monotonic() + 180
        while proc.poll() is None and time.monotonic() < deadline:
            if subprocess.run(["xdotool", "search", "--onlyvisible", "--name", "^Counter$"],
                              stdout=subprocess.DEVNULL, timeout=5).returncode == 0:
                break
            time.sleep(.2)
        else:
            raise RuntimeError("Counter never opened")
        window = first_frame(proc)
        print("Generated counter visible", window[1:], flush=True)
        ident, width, height = window
        subprocess.run(["xdotool", "mousemove", "900", "700"], check=True, timeout=5)
        seen = set()
        for count in range(3):
            time.sleep(1)
            frame = pixels(ident)[2]
            time.sleep(2)
            if frame in seen or frame != pixels(ident)[2]:
                raise RuntimeError(f"Expected a distinct, settled counter at step {count}")
            seen.add(frame)
            print("Stable counter frame", count, flush=True)
            if count < 2:
                subprocess.run(["xdotool", "mousemove", "--window", ident, str(width // 2),
                                str(height // 2), "click", "1", "mousemove", "900", "700"],
                               check=True, timeout=5)
        subprocess.run(["wmctrl", "-i", "-c", window[0]], check=True, timeout=10)
        out, _ = proc.communicate(timeout=20)
        event = json.loads(out)
        if proc.returncode or event["status"] != 0 or event["code"] != "GB000":
            raise ValueError("Close did not propagate the entry exit status")
        print("Three-command launch and clean exit passed")
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()


if __name__ == "__main__":
    if os.environ.get("GITHUB_ACTIONS") != "true" or not os.environ.get("DISPLAY", "").startswith(":"):
        raise SystemExit("Requires the isolated CI display")
    with tempfile.TemporaryDirectory() as tmp:
        wm = subprocess.Popen(["openbox", "--sm-disable"])
        try:
            launch(Path(sys.argv[1]).resolve(), Path(tmp))
        finally:
            wm.terminate()
            wm.wait(timeout=10)
