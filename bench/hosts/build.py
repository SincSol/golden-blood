"""Record standalone development builds from unmodified upstream release trees."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

HOSTS = {
    "blood-src": ("c28f09053cb2fdabfd3bd6ee6aa8222ad3614309", "30", "ui.smoke.main"),
    "zrowui": ("82a923a3f997e45214d17cb4e84adb0e420b96d8", "28", "zrowui_counter_demo.main"),
    "raktui": ("183d93c1fd254bd9915a28891b3c7313804e04cc", "28", "counter.main"),
}


def measure(base, host, out):
    revision, version, entry = HOSTS[host]
    root = base / host
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip() != revision:
        raise ValueError(f"Unexpected {host} revision")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=root):
        raise ValueError(f"Dirty checkout for {host}")
    compiler = base / ("v" + version) / "blood"
    env = dict(os.environ, BLOOD_JOBS="1", BLOOD_CACHE_DIR=str(out / "cache"),
               BLOOD_PKG_CACHE=str(base / "pkg28"), BLOOD_PKG_OFFICIAL_REPO=str(base / "blood-28"))
    pin = subprocess.check_output([compiler, "--version"], cwd=root, env=env, text=True).strip()
    if not pin.startswith("blood 0.0." + version + " "):
        raise ValueError(pin)
    binary = out / "app"
    for phase in ("fresh-store", "warm"):
        start = time.perf_counter_ns()
        result = subprocess.run([compiler, "build", "--dev", "--frozen", entry, "-o", binary],
                                cwd=root, env=env, capture_output=True)
        elapsed = time.perf_counter_ns() - start
        record = dict(host=host, revision=revision, compiler=pin, entry=entry,
                      phase=phase, elapsed_ns=elapsed, exit=result.returncode)
        (out / (phase + ".log")).write_bytes(result.stdout + result.stderr)
        if result.returncode == 0:
            record["bytes"] = binary.stat().st_size
            record["sha256"] = hashlib.sha256(binary.read_bytes()).hexdigest()
        print(json.dumps(record), flush=True)
        if result.returncode:
            return False
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("hosts", nargs="*")
    args = parser.parse_args()
    base = args.base.resolve()
    success = True
    for name in args.hosts or HOSTS:
        if name not in HOSTS:
            parser.error("Unknown host")
        target = Path(tempfile.mkdtemp(prefix=name + "-", dir=base))
        success &= measure(base, name, target)
    raise SystemExit(0 if success else 1)
