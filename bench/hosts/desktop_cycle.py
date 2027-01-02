"""Exercise the offline cycle in a fresh checkout of the pinned UI host."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def run(upstream, live):
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=upstream, text=True).strip() != (
            "c28f09053cb2fdabfd3bd6ee6aa8222ad3614309"):
        raise ValueError("Use the Blood 0.0.30 host")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for folder in ("std", "pkg"):
            shutil.copytree(upstream / folder, root / folder)
        (root / "workspace.blood").write_text('Workspace { members: ["std", "pkg/**", "apps/*"] }\n')
        for name, source in (("logic", "examples/counter/logic"), ("golden", "pkg/golden"),
                             ("contract", "adapters/contract"), ("lifetime", "adapters/contract/lifetime"),
                             ("desktop_cycle", "examples/counter/desktop_cycle")):
            dest = root / "apps" / name
            dest.mkdir(parents=True)
            for path in (ROOT / source).glob("*.blood"):
                if not path.stem.endswith("_tests"):
                    shutil.copyfile(path, dest / path.name)
        digest = hashlib.sha256((root / "apps/logic/count.blood").read_bytes()).hexdigest()
        print(sys.platform, "staged counter.logic SHA-256", digest, flush=True)
        exe = root / ("cycle.exe" if os.name == "nt" else "cycle")
        for args in (["check", "apps/desktop_cycle/main.blood"],
                     ["test", "apps/lifetime/session.blood"],
                     ["build", "--dev", "desktop_cycle.main", "-o", exe]):
            subprocess.run(["blood", *args], cwd=root, check=True)
        if live:
            subprocess.run([exe], cwd=root, check=True, timeout=45)
            print("Live window: increment, hide, stale refusal, resume at 1, increment to 2, close, stale refusal")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in ("--live", "--build"):
        raise SystemExit("Specify the pinned Blood checkout and --live or --build")
    run(Path(sys.argv[1]).resolve(), sys.argv[2] == "--live")
