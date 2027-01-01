"""Exercise a clean snapshot with a preinstalled Blood compiler, without changing pins."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def verify(binary, version, work, compare):
    env = dict(os.environ, BLOOD_CACHE_DIR=str(work / "cache"), BLOOD_JOBS="1")
    root = work / "fixture"
    root.mkdir()
    for folder in ("permission", "probe"):
        shutil.copytree(ROOT / "bench/toolchain" / folder, root / "bench/toolchain" / folder)
    manifest = (ROOT / "workspace.blood").read_text()
    if 'toolchain: "0.0.30"' not in manifest:
        raise ValueError("Review both compiler lanes before changing the root pin")
    # This compatibility control intentionally contains just the two M0 fixtures.
    (root / "workspace.blood").write_text(
        'Workspace { toolchain: "' + version +
        '", members: ["bench/toolchain/permission", "bench/toolchain/probe"] }\n')
    lock = (ROOT / "package.lock").read_bytes()
    (root / "package.lock").write_bytes(lock)

    def run(*args, fail=False):
        result = subprocess.run([binary, *args], cwd=root, env=env, text=True, capture_output=True)
        if bool(result.returncode) != fail:
            raise RuntimeError(f"blood {args} returned {result.returncode}\n{result.stdout}{result.stderr}")
        return result.stdout + result.stderr

    def require(condition, detail):
        if not condition:
            raise ValueError(detail)

    seen = run("--version").strip()
    require(seen.startswith("blood " + version + " "), seen)
    print(seen)
    print(run("--help").strip())
    run("pkg", "lock")
    require((root / "package.lock").read_bytes() == lock, "Lock changed")
    run("check", "--frozen")
    entry = "bench/toolchain/probe/main.blood"
    for verb in ("check", "lint", "test"):
        print(run(verb, entry).strip())
    for topic in ("naming", "style"):
        run("guide", topic)
    run("pkg", "search", "watch")
    run("map")
    run("show", "golden.perm.probe_value")
    modes = ("--dev", "--release", "") if compare else ("--dev",)
    for mode in modes:
        target = work / ((mode or "default") + (".exe" if os.name == "nt" else ""))
        run("build", *([mode] if mode else []), "toolchain_probe.main", "-o", str(target))
        subprocess.run([target], cwd=root, env=env, check=True)
        print(mode or "default", target.stat().st_size, "bytes")
    require((root / "package.lock").read_bytes() == lock, "Build changed lock")

    # Only manifests are needed to test name collisions. No UI library is loaded.
    for folder in ("one", "two"):
        (root / folder).mkdir()
        (root / folder / "package.blood").write_text('Package { name: "ui", caps: [] }\n')
    (root / "workspace.blood").write_text(
        'Workspace { toolchain: "' + version + '", members: ["one", "two"] }\n')
    error = json.loads(run("check", "--json", fail=True))
    require(error.get("error") == "workspace_refused" and
            all(name in error.get("message", "") for name in ("ui", "one/", "two/")), error)
    print(error["error"], error["message"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("blood", type=Path, help="path to the pinned executable")
    parser.add_argument("--partner", action="store_true", help="check the isolated 0.0.28 copy")
    parser.add_argument("--compare-modes", action="store_true", help="also compare release and default builds")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="golden-pin-") as directory:
        verify(args.blood.resolve(), "0.0.28" if args.partner else "0.0.30", Path(directory), args.compare_modes)
