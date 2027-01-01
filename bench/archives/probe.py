"""Exercise Blood's prebuilt consumer with a local test transport, never a live URL."""
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import shlex
import shutil
import subprocess
import tarfile
import tempfile
import time


def produce(work, cc):
    source = work / "value.c"
    source.write_text("#include <stdint.h>\nint32_t golden_fixture(void) { return 42; }\n")
    obj = work / "value.o"
    subprocess.run([cc, "-c", source, "-o", obj], check=True)
    lib = work / "libvalue.a"
    subprocess.run(["ar", "rcs", lib, obj], check=True, env={**os.environ, "ZERO_AR_DATE": "1"})
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w") as bundle:
        for name, data in [("lib/libvalue.a", lib.read_bytes()), ("include/value.h", b"#include <stdint.h>\nint32_t golden_fixture(void);\n")]:
            entry = tarfile.TarInfo(name)
            entry.size = len(data)
            bundle.addfile(entry, io.BytesIO(data))
    return gzip.compress(stream.getvalue(), mtime=0)


def tool(folder, name, body):
    path = folder / name
    path.write_text("#!/bin/sh\nset -eu\n" + body)
    path.chmod(0o700)
    return path


def check(work):
    target = {("Darwin", "arm64"): "macos-arm64", ("Linux", "x86_64"): "linux-x64"}[
        platform.system(), platform.machine()]
    version = subprocess.check_output(["blood", "--version"], text=True).strip()
    if not version.startswith("blood 0.0.30 "):
        raise SystemExit(f"Expected Blood 0.0.30, got {version}")
    print(version)
    cc = shutil.which("clang")
    if not cc:
        raise SystemExit("Expected clang")
    raw = produce(work, cc)
    digest = hashlib.sha256(raw).hexdigest()
    print(target, "C golden_fixture() -> int32", digest)
    archive = work / "fixture.tar.gz"
    archive.write_bytes(raw)
    log = work / "calls"
    wrappers = work / "tools"
    wrappers.mkdir()
    # Reject any request other than the exact fixture. Do not delegate to a network client.
    tool(wrappers, "curl", f"""
while [ "$#" -gt 0 ]; do
    case "$1" in
        -o) out=$2; shift 2 ;;
        --) shift; break ;;
        *) shift ;;
    esac
done
test "$#" -eq 1 && test "$1" = https://assets.invalid/fixture.tar.gz || exit 91
echo fetch >> {shlex.quote(str(log))}
cp {shlex.quote(str(archive))} "$out"
""")
    compiler = tool(wrappers, "clang", f"""
printf 'cc %s\\n' "$*" >> {shlex.quote(str(log))}
exec {shlex.quote(cc)} "$@"
""")
    env = {**os.environ, "PATH": str(wrappers) + os.pathsep + os.environ["PATH"],
           "BLOOD_CC": str(compiler), "BLOOD_CACHE_DIR": str(work / "cache"),
           "BLOOD_PKG_CACHE": str(work / "packages"), "BLOOD_JOBS": "1"}
    app = work / "consumer"
    app.mkdir()
    (app / "package.blood").write_text(f'''Package {{
    name: "consumer"
    caps: []
    ffi: Ffi {{
        symbols: ["golden_fixture"]
        archives: [Archive {{target: "{target}", url: "https://assets.invalid/fixture.tar.gz", sha256: "{digest}"}}]
        common: Link {{libs: ["value"]}}
    }}
}}
''')
    entry = app / "main.blood"
    entry.write_text('''namespace consumer
extern service Value {
    fn read() -> i32 = "golden_fixture"
}
pub fn main() -> u8 {
    provide { Value } {
        if Value.read() == 42 { 0 } else { 1 }
    }
}
''')
    binary = work / "sample"

    def run(label, args, rejection=None):
        log.write_text("")
        start = time.perf_counter_ns()
        result = subprocess.run(["blood", *args], cwd=app, env=env, text=True,
                                capture_output=True, timeout=120)
        ms = (time.perf_counter_ns() - start) / 1e6
        lines = log.read_text().splitlines()
        if rejection:
            if not result.returncode or rejection not in result.stderr + result.stdout:
                raise SystemExit(f"Expected {rejection}, got {result.returncode} {result.stderr}")
        elif result.returncode:
            raise SystemExit(result.stderr + result.stdout)
        native = sum(any(arg.endswith((".c", ".m", ".cpp", ".swift", ".kt"))
                         for arg in line.split()) for line in lines if line.startswith("cc "))
        fetches = lines.count("fetch")
        print(json.dumps(dict(phase=label, ms=round(ms, 3), exit=result.returncode,
                              fetches=fetches, compiler_calls=len(lines)-fetches,
                              native_sources=native)))
        if native or fetches != int(label in {"damaged", "install"}):
            raise SystemExit("Unexpected producer work or downloads")
        return lines

    build = ["build", "--dev", "consumer.main", "-o", binary]
    archive.write_bytes(raw + b"!")
    run("damaged", build, "SHA-256 mismatch")
    if binary.exists():
        raise SystemExit("Corrupt input produced a binary")
    archive.write_bytes(raw)
    lines = run("install", build)
    if not any(line.startswith("cc ") for line in lines):
        raise SystemExit("Compiler instrumentation was not active")
    subprocess.run([binary], check=True)
    archive.unlink()
    run("warm-check", ["check", "--offline"])
    run("warm", [*build, "--offline"])
    subprocess.run([binary], check=True)
    entry.write_text(entry.read_text().replace("else { 1 }", "else { 2 }"))
    lines = run("edited", [*build, "--offline"])
    if not any(line.startswith("cc ") for line in lines):
        raise SystemExit("Edited build produced no compiler trace")
    subprocess.run([binary], check=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        check(Path(tmp).resolve())
