"""Measure paired body edits with and without the real lifecycle package."""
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

from capture import collect
from report import InvalidTrace, LIMIT_NS, report, require

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bench/edit"))
from fixture import prepare, SCALES


def attach(root):
    pkg = root / "golden"
    pkg.mkdir()
    for name in ("package.blood", "lifecycle.blood", "error.blood"):
        shutil.copyfile(ROOT / "pkg/golden" / name, pkg / name)
    space = root / "workspace.blood"
    space.write_text(space.read_text().replace("members: [", 'members: ["golden", '))
    source = root / "counter/count.blood"
    package = source.with_name("package.blood")
    package.write_text(package.read_text().replace("deps: [", 'deps: [Dep { name: "golden", caps: [] }, '))
    source.write_text(source.read_text().replace("main() -> u8 {", """main() -> u8 {
    let app = golden.launch([])
    if !(golden.advance(mut app, .Start) is .Changed) { return 2 }
    defer { let _ = golden.advance(mut app, .Close) }
   """))


def pair(folder, output, scale, command, target, compiler, pairs):
    lanes = {}
    for lane in ("bare", "attached"):
        base = folder / lane
        base.mkdir()
        root = base / "app"
        path, body, _ = prepare(root, scale)["leaf", "body"]
        if lane == "attached":
            attach(root)
        binary = base / ("counter.exe" if os.name == "nt" else "counter")
        build = command == "build"
        argv = (["blood", "build", "--dev", "counter.main", "-o", binary] if build
                else ["blood", command, "counter/count.blood"])
        env = dict(os.environ, BLOOD_CACHE_DIR=str(base / "store"), BLOOD_JOBS="1")
        for _ in range(3):
            subprocess.run(argv, cwd=root, env=env, check=True, stdout=subprocess.DEVNULL, timeout=180)
        lanes[lane] = (path, body, dict(command=command, argv=argv, cwd=root,
                                        output=binary if build else None, env=env))

    def edit(lane, value):
        path, body, options = lanes[lane]
        path.write_text(body.replace("value: 1", f"value: {value}"))
        return options

    trace = output / f"{scale}-{command}.jsonl"
    with trace.open("x") as stream:
        collect(stream, target, compiler, "lifecycle-" + scale + "-" + platform.machine(),
                list(range(2, pairs + 2)), edit)
    return [json.loads(line) for line in trace.read_text().splitlines()]


def verdict(rows, trace):
    result = report(rows)
    return dict(**result, trace=str(trace), absolute_limit_ns=LIMIT_NS[result["command"]],
                tax_limit={"check": "100000000 ns", "build": "10%"}.get(result["command"], "absolute only"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pairs", type=int, default=30)
    args = parser.parse_args()
    require(args.pairs >= 2 and not args.pairs % 2, "GB741 Expected an even sample count")
    target = {"Darwin": "macos", "Linux": "linux", "Windows": "windows"}.get(platform.system())
    version = subprocess.check_output(["blood", "--version"], text=True).strip()
    require(version.startswith("blood 0.0.30 "), "GB744 Need Blood 0.0.30")
    compiler = hashlib.sha256(Path(shutil.which("blood")).read_bytes()).hexdigest()
    args.output.mkdir()
    status = 0
    for scale in SCALES:
        for command in ("check", "test", "build"):
            with tempfile.TemporaryDirectory() as tmp:
                rows = pair(Path(tmp), args.output, scale, command, target, compiler, args.pairs)
            trace = args.output / f"{scale}-{command}.jsonl"
            try:
                result = verdict(rows, trace.name)
                print(json.dumps(result), flush=True)
                if not result["within_budget"]:
                    status = max(status, 1)
            except InvalidTrace as error:
                print(trace.name, error, file=sys.stderr)
                status = 2
    return status


if __name__ == "__main__":
    raise SystemExit(main())
