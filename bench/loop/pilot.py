"""Check the timer on two identical bare fixtures. This is an A/A control."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

from capture import collect, profile, timing
from report import report

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "edit"))
from fixture import prepare


def run(folder, output, command, pairs):
    version = subprocess.check_output(["blood", "--version"], text=True).strip()
    if not version.startswith("blood 0.0.30 "):
        raise SystemExit("Expected Blood 0.0.30")
    digest = hashlib.sha256(Path(shutil.which("blood")).read_bytes()).hexdigest()
    target = {"Darwin": "macos", "Linux": "linux", "Windows": "windows"}.get(platform.system())
    lanes = {}
    for lane in ["bare", "attached"]:
        base = folder / lane
        base.mkdir()
        root = base / "app"
        src, a, b = prepare(root, "small")["leaf", "body"]
        binary = base / ("counter.exe" if os.name == "nt" else "counter")
        build = command == "build"
        argv = (["blood", "build", "--dev", "counter.main", "-o", binary] if build
                else ["blood", command, "counter/count.blood"])
        options = dict(command=command, argv=argv, cwd=root, output=binary if build else None,
                       env=dict(os.environ, BLOOD_CACHE_DIR=str(base / "store"), BLOOD_JOBS="1"))
        for _ in range(3):
            subprocess.run(argv, cwd=root, env=options["env"], check=True, capture_output=True)
        lanes[lane] = (options, src, {"A": a, "B": b})

    def edit(lane, revision):
        options, path, bodies = lanes[lane]
        path.write_text(bodies[revision])
        return options

    trace = output / (command + ".jsonl")
    with trace.open("x") as stream:
        collect(stream, target, digest, "aa-small-leaf-" + platform.machine(), ["B", "A"] * (pairs // 2), edit)
    rows = [json.loads(line) for line in trace.read_text().splitlines()]
    if any(row["exit"] for row in rows):
        raise SystemExit("Blood command failed. Inspect the raw trace.")
    if any(row.get("refused") or row.get("skipped") or row.get("passed", 1) != 1 for row in rows):
        raise SystemExit("Missing, skipped or refused test in pilot")
    if command != "test":
        print("A/A only", report(rows))
    else:
        if not any(row["cached"] for row in rows) or not any(row["executed"] for row in rows):
            raise SystemExit("Expected both a fresh execution and a cached verdict")
        print("test executions", sum(row.get("executed", 0) for row in rows),
              "cached verdicts", sum(row["cached"] for row in rows))
    with (output / (command + "-profiles.jsonl")).open("x") as stream:
        for lane, (options, _, _) in lanes.items():
            # Repeat unchanged input only after the timing series has finished.
            info = profile(options["argv"], cwd=options["cwd"], env=options["env"], expect_link=False)
            stream.write(json.dumps(dict(info, lane=lane)) + "\n")
            if command == "build":
                row = timing(**options, expect_unchanged=True)
                if row["exit"] or row["after"] is None:
                    raise SystemExit("Build control failed")
                print(lane, "unchanged output", row["flags"])
                subprocess.run([options["output"]], cwd=options["cwd"], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pairs", type=int, default=30)
    args = parser.parse_args()
    if args.pairs < 2 or args.pairs % 2:
        parser.error("An even pair count of at least two is required")
    args.output.mkdir(parents=True, exist_ok=False)
    for command in ("check", "test", "build"):
        with tempfile.TemporaryDirectory() as folder:
            run(Path(folder).resolve(), args.output, command, args.pairs)


if __name__ == "__main__":
    main()
