"""Short paired X11 observations. No screenshot, user session or release build."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bench/hosts"))
from linux import first_frame, pixels, usage


def prepare(base, cli, target_os="linux"):
    attached = base / "attached"
    bare = base / "bare"
    subprocess.run([cli, "new", attached, "--target", target_os, "--ui", "blood-ui"],
                   check=True, env=dict(os.environ, GOLDEN_HOME=str(ROOT)))
    bare.mkdir()
    shutil.copytree(attached / "logic", bare / "logic")
    shutil.copyfile(attached / "package.lock", bare / "package.lock")
    (bare / "workspace.blood").write_text('Workspace { toolchain: "0.0.30", members: ["logic", "presentation"] }\n')
    target = bare / "presentation"
    target.mkdir()
    package = (attached / "presentation/package.blood").read_text()
    package = "".join(line for line in package.splitlines(True) if 'name: "golden' not in line)
    (target / "package.blood").write_text(package)
    entry = (attached / "presentation/main.blood").read_text()
    if entry.count("desktop(counter.logic.initial(), draw, update)") != 1:
        raise ValueError("Changed starter entry")
    (target / "main.blood").write_text(entry.replace("desktop(counter.logic.initial(), draw, update)",
                                                       'ui.app.run("Counter", 480.0, 320.0, counter.logic.initial(), draw, update)'))
    expected = (attached / "package.lock").read_bytes()
    for root in (bare, attached):
        subprocess.run(["blood", "pkg", "fetch"], cwd=root, check=True)
        if (root / "package.lock").read_bytes() != expected:
            raise ValueError("Lock changed")
        subprocess.run(["blood", "build", "--dev", "--offline", "--frozen", "counter.desktop.main",
                        "-o", root / "demo"], cwd=root, check=True)
    print("logic", hashlib.sha256((bare / "logic/count.blood").read_bytes()).hexdigest(), flush=True)


def sample(root, pair, idle):
    binary = root / "demo"
    started = time.perf_counter_ns()
    proc = subprocess.Popen([binary], cwd=root)
    try:
        window, width, height = first_frame(proc)
        visible = time.perf_counter_ns() - started
        time.sleep(.75)
        before = pixels(window)[2]
        subprocess.run(["xdotool", "mousemove", "--window", window, str(width // 2), str(height // 2),
                        "click", "1", "mousemove", "900", "700"], check=True, timeout=5)
        time.sleep(1)
        if pixels(window)[2] == before:
            raise RuntimeError("Missing click response")
        ticks, rss = usage(proc.pid)
        then = time.perf_counter_ns()
        try:
            proc.wait(timeout=idle)
            raise RuntimeError("Unexpected early exit")
        except subprocess.TimeoutExpired:
            pass
        elapsed = time.perf_counter_ns() - then
        end_ticks, end_rss = usage(proc.pid)
        subprocess.run(["wmctrl", "-i", "-c", window], check=True, timeout=5)
        if proc.wait(timeout=15):
            raise RuntimeError("Unclean close")
        return dict(pair=pair, lane=root.name, visible_upper_ns=visible, width=width, height=height,
                    dev_bytes=binary.stat().st_size, start_rss=rss, end_rss=end_rss, idle_ns=elapsed,
                    ticks=end_ticks - ticks, ticks_per_second=os.sysconf("SC_CLK_TCK"))
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()


def run(base, cli):
    prepare(base, cli)
    with subprocess.Popen(["openbox", "--sm-disable"]) as wm:
        try:
            subprocess.run(["xdotool", "mousemove", "900", "700"], check=True, timeout=5)
            for lane in ("bare", "attached"):
                sample(base / lane, -1, 1)
            for pair in range(4):
                order = ("bare", "attached") if pair % 2 == 0 else ("attached", "bare")
                for lane in order:
                    print("PAIR " + json.dumps(sample(base / lane, pair, 5), sort_keys=True), flush=True)
        finally:
            wm.terminate()


if __name__ == "__main__":
    if os.environ.get("GITHUB_ACTIONS") != "true" or not os.environ.get("DISPLAY", "").startswith(":"):
        raise SystemExit("Use an isolated CI display")
    with tempfile.TemporaryDirectory() as tmp:
        run(Path(tmp), Path(sys.argv[1]).resolve())
