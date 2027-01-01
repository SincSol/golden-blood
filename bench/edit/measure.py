"""Measure bare Blood in isolated fixture checkouts. Use a fresh output directory."""
import argparse
import csv
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

from fixture import prepare, SCALES


def run_lane(work, scale, verb, samples, jobs, writer, profiles):
    root = work / "app"
    variants = prepare(root, scale)
    env = dict(os.environ, BLOOD_CACHE_DIR=str(work / "cache"), BLOOD_JOBS=str(jobs))
    command = ["blood", verb]
    if verb == "build":
        command.extend(["--dev", "counter.main", "-o", str(work / "counter")])
    else:
        command.append("counter/count.blood")

    def invoke(phase, index, node="-", edit="control", revision="A"):
        profile = phase == "profile"
        args = command + (["--self-profile-json"] if profile else [])
        start = time.perf_counter_ns()
        result = subprocess.run(args, env=env, cwd=root, text=True, capture_output=True)
        elapsed = time.perf_counter_ns() - start
        counts = dict(re.findall(r"(executed|cached|passed)=(\d+)", result.stdout + result.stderr))
        writer.writerow([scale, verb, node, edit, phase, index, revision, elapsed,
                         result.returncode, *(counts.get(k, "0" if verb == "test" else "")
                                              for k in ("executed", "cached", "passed"))])
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
        if verb == "test" and counts.get("passed") != "1":
            raise ValueError("expected one passing test")
        if profile:
            report = json.loads(next(line for line in result.stderr.splitlines()
                                     if line.startswith('{"profile":')))
            query = report.get("query", {})
            stages = {s["stage"]: s["exclusive_ns"] for s in report["stages"]}
            profiles.write(json.dumps(dict(scale=scale, verb=verb, node=node, edit=edit,
                                           stages_ns=stages, rebuilds=query.get("rebuilds"),
                                           rechecked=query.get("rechecked"))) + "\n")

    invoke("cold", 0)
    for i in range(3):
        invoke("prime", i)
    for i in range(samples):
        invoke("warm", i)
    for phase in ("warm", "profile"):
        for (node, edit), (path, original, changed) in variants.items():
            for i in range(samples if phase == "warm" else 1):
                path.write_text(original if i % 2 else changed)
                invoke(phase, i, node, edit, "A" if i % 2 else "B")
            if phase == "profile":
                path.write_text(original)
                invoke("restore", 0, node, edit)
    if verb == "build":
        subprocess.run([work / "counter"], cwd=root, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--samples", type=int, default=30)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--commands", nargs="+", choices=["check", "test", "build"],
                        default=["check", "test", "build"])
    args = parser.parse_args()
    if args.samples < 2 or args.samples % 2 or args.jobs < 1:
        parser.error("Use a positive worker limit and an even sample count of at least two")
    version = subprocess.check_output(["blood", "--version"], text=True).strip()
    if not version.startswith("blood 0.0.30 "):
        raise SystemExit("Expected Blood 0.0.30")
    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "runs.csv").open("w", newline="", buffering=1) as rows, (
        args.output / "profiles.jsonl"
    ).open("w") as profiles:
        writer = csv.writer(rows, lineterminator="\n")
        writer.writerow("scale command node edit phase index revision elapsed_ns exit executed cached passed".split())
        for scale in SCALES:
            for verb in args.commands:
                print(version, scale, verb, flush=True)
                with tempfile.TemporaryDirectory(prefix="golden-edit-") as folder:
                    run_lane(Path(folder), scale, verb, args.samples, args.jobs, writer, profiles)
                rows.flush()
                profiles.flush()


if __name__ == "__main__":
    main()
