"""Measure completed body edits through a verified headless host response."""
import argparse
import csv
import hashlib
from pathlib import Path
import shutil
import sys
import tempfile
import time

from runtime import Receiver, host, image, pinned

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "edit"))
from fixture import prepare, SCALES


def run(folder, scale, samples, writer):
    root = folder / "app"
    edits = prepare(root, scale)
    path = root / "counter/count.blood"
    lines = path.read_text().splitlines()
    signature = '@export("fixture_value") pub fn value(n: u64) -> u64'
    lines[2:4] = ["@repr(C) pub struct State { pub counter: u64 }", signature + " { n + count() }"]
    path.write_text("\n".join(lines) + "\n")
    manifest = root / "counter/package.blood"
    manifest.write_text(manifest.read_text().replace('caps: [], deps:',
                        'caps: [], ffi: Ffi { symbols: ["fixture_value"] }, deps:'))
    manifests = tuple(p.read_bytes() for p in sorted(root.glob("*/package.blood")))
    base = SCALES[scale] - 3
    binary = host(folder)
    with Receiver(binary) as listener:
        for phase, node, count in [("cold", "-", 1), ("prime", "-", 3), ("warm", "-", samples),
                                   ("warm", "leaf", samples), ("warm", "shared", samples)]:
            for index in range(count):
                revision = "A"
                expected = 7 + base
                if node != "-":
                    src, a, b = edits[node, "body"]
                    if index % 2 == 0:
                        revision = "B"
                        expected += 1 if node == "leaf" else base - 1
                    src.write_text(b if revision == "B" else a)
                name = f"image{listener.generation}"
                start = time.perf_counter_ns()
                result = image(root, "counter", name, interface=signature, manifests=manifests)
                built = time.perf_counter_ns()
                reply = listener.send(result, expected)
                elapsed = time.perf_counter_ns() - start
                writer.writerow([scale, node, phase, index, revision, elapsed, built - start,
                                 expected, *reply.split()])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--samples", type=int, default=30)
    parser.add_argument("--scale", choices=list(SCALES), nargs="+", default=list(SCALES))
    args = parser.parse_args()
    if args.samples < 2 or args.samples % 2:
        parser.error("Choose a positive even sample count")
    pinned()
    print(hashlib.sha256(Path(shutil.which("blood")).read_bytes()).hexdigest(), flush=True)
    with args.output.open("x", newline="", buffering=1) as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow("scale node phase index revision elapsed_ns build_ns expected host generation counter observed".split())
        for scale in args.scale:
            print(scale, flush=True)
            with tempfile.TemporaryDirectory() as tmp:
                run(Path(tmp).resolve(), scale, args.samples, writer)


if __name__ == "__main__":
    main()
