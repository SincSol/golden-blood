"""Time completed writes through a verified process restart, without a UI."""
import argparse
import csv
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from fixture import prepare, SCALES


def measure(root, scale, writer, samples):
    variants = prepare(root, scale)
    main = root / "counter/count.blood"
    base = SCALES[scale] - 3
    # Observe changed logic through the actual process exit. Metadata-only edits keep the result.
    main.write_text(main.read_text().replace("if count() > 0 { 0 } else { 1 }",
        f"if count() == {base} {{ 0 }} else if count() == {base+1} {{ 1 }} "
        f"else if count() == {2*base-1} {{ 2 }} else {{ 3 }}"))
    binary = root.parent / "counter"
    env = dict(os.environ, BLOOD_CACHE_DIR=str(root.parent / "cache"), BLOOD_JOBS="1")
    command = ["blood", "build", "--dev", "counter.main", "-o", binary]

    def restart(phase, index, node="-", edit="control", revision="A"):
        expected = 0
        if revision == "B" and edit == "body":
            expected = 1 if node == "leaf" or scale == "small" else 2
        start = time.perf_counter_ns()
        build = subprocess.run(command, cwd=root, env=env, capture_output=True, timeout=180)
        built = time.perf_counter_ns()
        observed = "" if build.returncode else subprocess.run([binary], cwd=root, timeout=15).returncode
        elapsed = time.perf_counter_ns() - start
        writer.writerow([scale, node, edit, phase, index, revision, elapsed, built - start,
                         build.returncode, expected, observed])
        if build.returncode or observed != expected:
            raise RuntimeError(f"Expected {expected}, observed {observed}. {build.stderr.decode()}")

    restart("cold", 0)
    for i in range(3):
        restart("prime", i)
    for i in range(samples):
        restart("warm", i)
    for (node, edit), (path, original, changed) in variants.items():
        for i in range(samples):
            path.write_text(original if i % 2 else changed)
            restart("warm", i, node, edit, "A" if i % 2 else "B")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--samples", type=int, default=30)
    parser.add_argument("--scale", choices=list(SCALES), nargs="+", default=list(SCALES))
    args = parser.parse_args()
    if args.samples < 2 or args.samples % 2:
        parser.error("Choose a positive even sample count")
    version = subprocess.check_output(["blood", "--version"], text=True).strip()
    if not version.startswith("blood 0.0.30 "):
        raise SystemExit("Expected Blood 0.0.30")
    print(version, hashlib.sha256(Path(shutil.which("blood")).read_bytes()).hexdigest(), flush=True)
    with args.output.open("x", newline="", buffering=1) as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow("scale node edit phase index revision elapsed_ns build_ns exit expected observed".split())
        for scale in args.scale:
            print(scale, flush=True)
            with tempfile.TemporaryDirectory() as folder:
                measure(Path(folder).resolve() / "app", scale, writer, args.samples)


if __name__ == "__main__":
    main()
