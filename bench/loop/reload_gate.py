"""Time leaf body edits through an acknowledged POSIX test receiver."""
import argparse
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import platform
import shutil
import sys
import tempfile
import time

from gate import ROOT, SCALES, attach, prepare, verdict
from report import require

sys.path.insert(0, str(ROOT / "bench/reload"))
from runtime import Receiver, host, image, pinned

SIGNATURE = '@export("fixture_value") pub fn value(n: u64) -> u64'


def setup(folder, scale, attached, stack):
    folder.mkdir()
    root = folder / "app"
    leaf, body, _ = prepare(root, scale)["leaf", "body"]
    if attached:
        attach(root)
    path = root / "counter/count.blood"
    # Replace only the executable entry and test. Keep the growth workload.
    lines = path.read_text().splitlines()
    end = next(i for i, line in enumerate(lines) if line.startswith('test "counter advances"'))
    hooks = "" if not attached else """
    let app = golden.launch([])
    if !(golden.advance(mut app, .Start) is .Changed) { return 0u64 }
    defer { let _ = golden.advance(mut app, .Close) }
"""
    lines[2:end + 1] = ["@repr(C) pub struct State { pub counter: u64 }",
                        SIGNATURE + " {" + hooks + " n + count() }"]
    path.write_text("\n".join(lines) + "\n")
    manifest = root / "counter/package.blood"
    manifest.write_text(manifest.read_text().replace("caps: [], deps:",
                        'caps: [], ffi: Ffi { symbols: ["fixture_value"] }, deps:', 1))
    manifests = tuple(p.read_bytes() for p in sorted(root.glob("*/package.blood")))
    receiver = stack.enter_context(Receiver(host(folder)))

    def measure(value):
        leaf.write_text(body.replace("value: 1", f"value: {value}"))
        expected = 7 + SCALES[scale] - 4 + value
        name = f"image{receiver.generation}"
        start = time.perf_counter_ns()
        artifact = image(root, "counter", name, interface=SIGNATURE, manifests=manifests)
        response = receiver.send(artifact, expected)
        return time.perf_counter_ns() - start, response

    for warmup in range(1, 4):
        measure(warmup)
    return measure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pairs", type=int, default=30)
    args = parser.parse_args()
    require(args.pairs >= 2 and args.pairs % 2 == 0, "GB741 Need complete pairs")
    pinned()
    target = {"Darwin": "macos", "Linux": "linux"}.get(platform.system())
    require(target, "GB731 POSIX receiver unavailable")
    compiler = hashlib.sha256(Path(shutil.which("blood")).read_bytes()).hexdigest()
    args.output.mkdir()
    failed = False
    for scale in SCALES:
        path = args.output / f"{scale}-reload.jsonl"
        with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack, path.open("x") as stream:
            lanes = {lane: setup(Path(tmp) / lane, scale, lane == "attached", stack)
                     for lane in ("bare", "attached")}
            for pair in range(args.pairs):
                order = ("bare", "attached") if pair % 2 == 0 else ("attached", "bare")
                for lane in order:
                    elapsed, reply = lanes[lane](pair + 4)
                    row = dict(command="reload", workload="receiver-" + scale, pair=pair,
                               phase="warm", target=target, profile=False, revision=pair + 4,
                               compiler=compiler, lane=lane, elapsed_ns=elapsed, exit=0,
                               flags=[], reply=reply)
                    print(json.dumps(row, sort_keys=True), file=stream, flush=True)
        result = verdict([json.loads(line) for line in path.read_text().splitlines()], path.name)
        print(json.dumps(result), flush=True)
        failed |= not result["within_budget"]
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
