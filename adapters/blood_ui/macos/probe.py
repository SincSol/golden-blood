"""Verify the counter in a private workspace, optionally on a graphical Mac."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "bench/runtime"))
import desktop_pair


def metal_trace(binaries):
    # Run after both timed lanes. Never pool traced frames with the budget samples.
    for lane in ("bare", "attached"):
        run = subprocess.run([binaries[lane]], capture_output=True, text=True, check=True,
                             timeout=30, env=dict(os.environ, BLOOD_UI_METAL_TRACE="2"))
        print("Metal diagnostic", lane, flush=True)
        lines = [line for line in run.stderr.splitlines() if line.startswith("ui metal trace: ")]
        if not lines:
            raise RuntimeError("Missing Metal diagnostic")
        for line in lines:
            print(line, flush=True)


def measure(binaries):
    try:
        desktop_pair.run(binaries)
    except RuntimeError:
        try:
            metal_trace(binaries)
        except (RuntimeError, OSError, subprocess.SubprocessError) as error:
            print("Additional Metal diagnostic failed", type(error).__name__, flush=True)
        raise
    metal_trace(binaries)


def run(source, live):
    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True, cwd=source).strip()
    if rev != "c28f09053cb2fdabfd3bd6ee6aa8222ad3614309":
        raise SystemExit("Expected Blood v0.0.30")
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        for folder in ("std", "pkg"):
            shutil.copytree(source / folder, stage / folder)
        (stage / "workspace.blood").write_text('Workspace { members: ["std", "pkg/**", "apps/*"] }\n')
        (stage / "apps").mkdir()
        binaries = desktop_pair.build(stage, stage)
        target = stage / "apps/mac_counter"
        target.mkdir()
        for item in (HERE / "package.blood", HERE / "menu.m", ROOT / "examples/counter/macos/main.blood"):
            shutil.copyfile(item, target / item.name)
        subprocess.run(["xcrun", "clang", "-fobjc-arc", "-Wall", "-Werror", "-fsyntax-only",
                        target / "menu.m"], check=True)
        for command in (["check", "apps/mac_counter/main.blood"],
                        ["test", "apps/mac_counter/main.blood", "-k", "no application means"],
                        ["build", "--dev", "mac_counter.main", "-o", "mac-counter"]):
            subprocess.run(["blood", *command], cwd=stage, check=True)
        if not live:
            print("Compiled only. Visibility, menu delivery and frame budgets UNVERIFIED.")
            return
        result = subprocess.run([stage / "mac-counter"], cwd=stage, timeout=30)
        if result.returncode == 11:
            raise SystemExit("UNVERIFIED. Run on a graphical Mac with a Metal device. Window open failed (11).")
        result.check_returncode()
        print("Two native visibility cycles, one menu, one increment, clean exit.", flush=True)
        measure(binaries)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("blood_source", type=Path)
    parser.add_argument("--live", action="store_true", help="Open disposable counter windows on a graphical Mac")
    args = parser.parse_args()
    run(args.blood_source, args.live)
