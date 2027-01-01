"""Exercise the receiver against the pinned host types without installing an app."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from run import PIN

ROOT = Path(__file__).resolve().parents[3]


def run(source):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=source, text=True).strip()

    if git("rev-parse", "HEAD") != PIN or git("status", "--porcelain"):
        raise ValueError("Expected clean zrowui " + PIN)
    members = {
        "core": "pkg/golden", "port": "adapters/contract",
        "lifetime": "adapters/contract/lifetime",
        "receiver": "adapters/zrowui/android", "input": "adapters/zrowui/android/partner",
    }
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "upstream"
        shutil.copytree(source, root, ignore=shutil.ignore_patterns(".git"))
        workspace = root / "workspace.blood"
        paths = "".join(f'"app/{name}", ' for name in members)
        workspace.write_text(workspace.read_text().replace("members: [", "members: [" + paths, 1))
        for name, folder in members.items():
            dest = root / "app" / name
            dest.mkdir()
            for file in (ROOT / folder).glob("*.blood"):
                if not file.stem.endswith("_tests"):
                    shutil.copyfile(file, dest / file.name)
        lock = root / "package.lock"
        before = lock.read_bytes()
        subprocess.run(["blood", "pkg", "fetch"], cwd=root, check=True)
        if before != lock.read_bytes():
            raise ValueError("Partner lock changed")
        output = Path(tmp) / ("input.exe" if sys.platform == "win32" else "input")
        subprocess.run(["blood", "check", "--frozen", "app/input/main.blood"], cwd=root, check=True)
        subprocess.run(["blood", "build", "--dev", "--frozen", "activity_input.main", "-o", output],
                       cwd=root, check=True)
        subprocess.run([output], cwd=root, check=True, timeout=15)
        ir = Path(tmp) / "android-ir"
        subprocess.run(["blood", "build", "--dev", "--frozen", "--target", "android-arm64",
                        "--emit", "ir", "activity_input.main", "-o", ir], cwd=root, check=True)
        manifest = (ir / "MANIFEST.txt").read_text().splitlines()
        if manifest[:3] != ["schema: b2.seed.ir.v1", "entry: activity_input.main",
                            "target: aarch64-unknown-linux-android28"] or not any(ir.glob("*.ll")):
            raise ValueError("Expected Android arm64 API 28 IR for the partner receiver")
        print("zrowui host types, two Activity generations and one back exit passed on desktop")


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
