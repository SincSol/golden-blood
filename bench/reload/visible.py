"""One Linux Xvfb click before and after a compatible body edit."""
import os
from pathlib import Path
import select
import shutil
import subprocess
import sys
import tempfile
import time

from runtime import HERE, image, pinned

sys.path.insert(0, str(HERE.parent / "hosts"))
from linux import first_frame, pixels


def receipt(proc, expected):
    if not select.select([proc.stdout], [], [], 15)[0]:
        raise TimeoutError(f"No host receipt for {expected}")
    actual = proc.stdout.readline().strip()
    if actual != expected:
        raise RuntimeError(f"Expected {expected}, got {actual!r}")
    print("LIVE", actual, flush=True)


def click(proc, window, before, expected):
    identifier, width, height = window
    subprocess.run(["xdotool", "mousemove", "--window", identifier, str(width // 2), str(height // 2),
                    "click", "1", "mousemove", "900", "700"], check=True, timeout=10)
    receipt(proc, expected)
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        current = pixels(identifier)[2]
        if current != before:
            observed = time.perf_counter_ns()
            time.sleep(.4)
            if pixels(identifier)[2] == current:
                return current, observed
        time.sleep(.04)
    raise RuntimeError("No stable visual change after callback")


def exchange(work, binary):
    package = work / "sample"
    package.mkdir()
    manifest = 'Package { name: "sample", caps: [], ffi: Ffi { symbols: ["fixture_value"] } }\n'
    (package / "package.blood").write_text(manifest)
    body = (HERE / "image.blood").read_text()
    source = package / "value.blood"
    source.write_text(body)

    def compile_image(name):
        declaration, = [s.split("{")[0] for s in source.read_text().splitlines() if "pub fn value(" in s]
        return image(package, "sample", name, interface=declaration,
                     manifests=(package / "package.blood").read_bytes())

    original = compile_image("initial")
    proc = subprocess.Popen([binary], cwd=work, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    try:
        receipt(proc, "pending 1")
        window = first_frame(proc)
        time.sleep(1)
        six = pixels(window[0])[2]
        seven, _ = click(proc, window, six, "click 1 1 6 7")
        if body.count("n + 1") != 1:
            raise RuntimeError("Expected one body edit site")
        source.write_text(body.replace("n + 1", "n + 2"))
        start = time.perf_counter_ns()
        updated = compile_image("next")
        if original[1:] != updated[1:]:
            raise RuntimeError("Unexpected ABI or manifest change")
        proc.stdin.write("s")
        proc.stdin.flush()
        receipt(proc, "retired 1 active 2")
        if pixels(window[0])[2] != seven:
            raise RuntimeError("Unexpected repaint while retiring the first image")
        nine, observed = click(proc, window, seven, "click 2 2 7 9")
        if nine == six:
            raise RuntimeError("Counter returned to its initial state")
        if select.select([proc.stdout], [], [], .2)[0] or proc.poll() is not None:
            raise RuntimeError("Extra callback or host exit")
        print("LIVE acknowledged_ns", observed - start)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
        proc.stdin.close()
        proc.stdout.close()


if __name__ == "__main__":
    if os.environ.get("GITHUB_ACTIONS") != "true" or not os.environ.get("DISPLAY", "").startswith(":"):
        raise SystemExit("Only run on the dedicated Linux CI display")
    pinned()
    root = Path("upstream").resolve()
    shutil.copytree(HERE.parents[1] / "examples/probes/live_reload", root / "apps/live_probe")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        binary = work / "live"
        subprocess.run(["blood", "check", "apps/live_probe/main.blood"], cwd=root, check=True)
        subprocess.run(["blood", "build", "--dev", "--export-rt", "live_probe.main", "-o", binary],
                       cwd=root, check=True)
        exchange(work, binary)
