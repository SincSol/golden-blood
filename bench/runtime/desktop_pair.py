"""Pair real, onscreen counter submissions on a disposable CI desktop."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[2]
SCENE = ROOT / "examples/counter/presentation"


def build(upstream, out):
    apps = upstream / "apps"
    for name, source, paths in (
        ("logic", "examples/counter/logic", ["package", "count"]),
        ("contract", "adapters/contract", ["package", "port"]),
        ("work", "pkg/golden/work", ["package", "pool"]),
        ("golden", "pkg/golden", [p.stem for p in (ROOT / "pkg/golden").glob("*.blood")
                                  if not p.stem.endswith("_tests")]),
    ):
        folder = apps / name
        # Windows stages logic and the port for the earlier ordering test.
        folder.mkdir(exist_ok=True)
        for stem in paths:
            original = ROOT / source / (stem + ".blood")
            target = folder / original.name
            if not target.exists():
                shutil.copyfile(original, target)
            elif target.read_bytes() != original.read_bytes():
                raise ValueError(f"Staged source mismatch for {name}/{stem}")
    dest = apps / "frame_probe"
    dest.mkdir()
    shutil.copyfile(SCENE / "scene.blood", dest / "scene.blood")
    binaries = {}
    for lane in ("bare", "attached"):
        deps = ['Dep { name: "ui", allow_ffi: true }', 'Dep { name: "ui.tokens" }', 'Dep { name: "counter.logic" }']
        if lane == "attached":
            deps.extend('Dep { name: "' + name + '" }' for name in ("golden", "golden.contract", "golden.work"))
        (dest / "package.blood").write_text('Package { name: "frame_probe", caps: [.Clock, .Stdio], deps: [' +
                                            ", ".join(deps) + '] }\n')
        shutil.copyfile(SCENE / (lane + ".blood"), dest / "main.blood")
        subprocess.run(["blood", "check", "apps/frame_probe/main.blood"], cwd=upstream, check=True)
        subprocess.run(["blood", "build", "--dev", "frame_probe.main", "-o", out / lane], cwd=upstream, check=True)
        binaries[lane] = out / (lane + (".exe" if os.name == "nt" else ""))
    return binaries


def sample(binary):
    start = time.perf_counter_ns()
    with subprocess.Popen([binary], stdout=subprocess.PIPE) as proc:
        limit = threading.Timer(30, proc.kill)
        limit.start()
        try:
            marker = proc.stdout.readline().strip()
            first = time.perf_counter_ns() - start
            rows = proc.stdout.readlines()
            status = proc.wait()
        finally:
            limit.cancel()
            limit.join()
    if marker != b"presented" or status or len(rows) != 12:
        raise RuntimeError(f"{binary.name} missing onscreen present or incomplete scene, exit {status}")
    frames, calls = [], []
    for line in rows:
        frame, call = map(int, line.split())
        if frame <= 0 or not 0 <= call <= frame:
            raise RuntimeError("Invalid counter timestamp")
        frames.append(frame)
        calls.append(call)
    return dict(first_ns=first, frame_ns=frames, dispatch_ns=calls)


def compare(pairs):
    if len(pairs) != 20:
        raise ValueError("Need 20 complete pairs")
    first = {}
    late = {}
    for lane in ("bare", "attached"):
        rows = [pair[lane] for pair in pairs]
        first[lane] = sorted(row["first_ns"] for row in rows)[18]
        late[lane] = sum(ns > 16_666_667 for row in rows for ns in row["frame_ns"])
    calls = sorted(ns for pair in pairs for ns in pair["attached"]["dispatch_ns"])
    if len(calls) != 240 or calls[227] <= 0:
        raise ValueError("Missing dispatch time")
    return dict(first_p95_ns=first, added_ns=first["attached"] - first["bare"],
                dispatch_p95_ns=calls[227], late=late, added_late=late["attached"] - late["bare"])


def check(report):
    if report["added_ns"] > 20_000_000 or report["dispatch_p95_ns"] > 10_000 or report["added_late"] > 0:
        raise RuntimeError("Desktop budget exceeded")


def run(binaries):
    pairs = []
    for index in range(-1, 20):
        order = ("bare", "attached") if index % 2 == 0 else ("attached", "bare")
        pair = {lane: sample(binaries[lane]) for lane in order}
        if index >= 0:
            print("Present pair", index, json.dumps(pair), flush=True)
            pairs.append(pair)
    summary = compare(pairs)
    print("Present summary", json.dumps(summary), flush=True)
    check(summary)


if __name__ == "__main__":
    if os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("GOLDEN_RUNNER") != "github-hosted":
        raise SystemExit("Requires an isolated hosted desktop")
    with tempfile.TemporaryDirectory() as directory:
        run(build(Path(sys.argv[1]).resolve(), Path(directory)))
