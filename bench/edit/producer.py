"""Archive producer experiment only. Never run as part of a consumer edit."""
import argparse
import csv
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time

from fixture import prepare, SCALES


def native(root, scale, node):
    prepare(root, scale)
    folder = root / "counter"
    manifest = folder / "package.blood"
    ffi = 'ffi: Ffi { symbols: ["fixture_read"], common: Link { c_sources: ["input.c"] } }'
    manifest.write_text(manifest.read_text().replace("caps: [], deps:", "caps: [], " + ffi + ", deps:"))
    source = root / node / "count.blood"
    source.write_text(source.read_text().replace("count()", "count(input: u64)").replace(
        "State { value: 1 }", "State { value: input }"))
    if node == "shared":
        for client in root.glob("part*/count.blood"):
            client.write_text(client.read_text().replace("count() -> u64 { shared.count()",
                                                          "count(input: u64) -> u64 { shared.count(input)"))
    main = folder / "count.blood"
    base = SCALES[scale] - 3
    increment = 1 if node == "leaf" else base - 1
    body = main.read_text().splitlines()
    body[0] += ' ; extern service Input { fn read() -> u64 = "fixture_read" }'
    body[1] = body[1].replace("count() ->", "count(input: u64) ->")
    body[1] = re.sub(r"(leaf|part[0-9]+)\.count\(\)", lambda match:
                     match[1] + (".count(input)" if (match[1] == "leaf") == (node == "leaf")
                                 else ".count()"), body[1])
    body[2] = ("pub fn main() -> u8 { provide { Input } { let n = count(Input.read()); " +
               f"if n == {base} {{ 0 }} else if n == {base+increment} {{ 1 }} else {{ 2 }}" + " } }")
    body[3] = 'test "counter advances" { provide { Input } { assert count(Input.read()) > 0 } }'
    main.write_text("\n".join(body) + "\n")
    path = folder / "input.c"
    a = "#include <stdint.h>\nuint64_t fixture_read(void) { return 1; }\n"
    path.write_text(a)
    return path, [a, a.replace("return 1", "return 2")]


def measure(work, scale, node, command, samples, writer):
    root = work / "app"
    source, versions = native(root, scale, node)
    binary = work / "counter"
    env = dict(os.environ, BLOOD_CACHE_DIR=str(work / "cache"), BLOOD_JOBS="1")
    build = command in {"build", "restart"}
    args = (["blood", "build", "--dev", "counter.main", "-o", binary] if build else
            ["blood", command, "counter/count.blood"])
    for phase, count in [("cold", 1), ("prime", 3), ("unchanged", samples), ("warm", samples)]:
        for i in range(count):
            revision = (i + 1) % 2 if phase == "warm" else 0
            if phase == "warm":
                source.write_text(versions[revision])
            start = time.perf_counter_ns()
            result = subprocess.run(args, cwd=root, env=env, text=True, capture_output=True, timeout=180)
            compiled = time.perf_counter_ns()
            code = ""
            if build and not result.returncode:
                code = subprocess.run([binary], cwd=root, timeout=15).returncode
            end = time.perf_counter_ns() if command == "restart" else compiled
            output = result.stdout + result.stderr
            counts = dict(re.findall(r"(executed|cached|passed|skipped|refused)=(\d+)", output))
            writer.writerow([scale, node, command, phase, i, "AB"[revision], end - start,
                             result.returncode, code, *(counts.get(k, "0" if command == "test" else "")
                             for k in ("executed", "cached", "passed", "skipped", "refused"))])
            if result.returncode:
                raise RuntimeError(output)
            if build and code != revision:
                raise RuntimeError(f"Expected revision {revision}, observed {code}")
            if command == "test" and (counts.get("passed") != "1" or
                                      counts.get("refused") != "0" or counts.get("skipped") != "0"):
                raise RuntimeError(output)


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
        writer.writerow("scale node command phase index revision elapsed_ns exit observed executed cached passed skipped refused".split())
        for scale in args.scale:
            for node in ("leaf", "shared"):
                for command in ("check", "test", "build", "restart"):
                    print(scale, node, command, flush=True)
                    with tempfile.TemporaryDirectory() as folder:
                        measure(Path(folder).resolve(), scale, node, command, args.samples, writer)


if __name__ == "__main__":
    main()
