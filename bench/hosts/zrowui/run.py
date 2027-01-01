"""Stage two probes in a disposable checkout. Never alter the upstream source tree."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

PIN = "82a923a3f997e45214d17cb4e84adb0e420b96d8"
PROBES = Path(__file__).resolve().parents[3] / "examples/probes/zrowui"


def run(source):
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=source, text=True).strip() != PIN:
        raise SystemExit("Expected zrowui v0.4.1 at " + PIN)
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=source):
        raise SystemExit("Expected a clean zrowui checkout")
    with tempfile.TemporaryDirectory() as work:
        root = Path(work) / "zrowui"
        shutil.copytree(source, root, ignore=shutil.ignore_patterns(".git"))
        config = root / "workspace.blood"
        config.write_text(config.read_text().replace("members: [",
                          'members: ["app/zlane_probe", "app/zloop_probe",', 1))
        for name, folder in [("zlane_probe", PROBES / "lane"), ("zloop_probe", PROBES)]:
            member = root / "app" / name
            member.mkdir()
            for file in folder.glob("*.blood"):
                shutil.copy(file, member)
        lock = (root / "package.lock").read_bytes()
        subprocess.run(["blood", "pkg", "fetch"], cwd=root, check=True)
        if lock != (root / "package.lock").read_bytes():
            raise SystemExit("Partner lock changed")
        for name in ("zlane_probe", "zloop_probe"):
            subprocess.run(["blood", "check", "--frozen", f"app/{name}/main.blood"],
                           cwd=root, check=True)
            output = Path(work) / (name + (".exe" if os.name == "nt" else ""))
            cmd = ["blood", "build", "--dev", "--frozen", name + ".main", "-o", output]
            build = subprocess.run(cmd, cwd=root, text=True, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT)
            if build.returncode and sys.platform == "darwin" and name == "zloop_probe" and (
                "NSViewCornerConfiguration" in build.stdout and "window_view.inc:110" in build.stdout
            ):
                print(build.stdout)
                print("::warning::UNVERIFIED zrowui WindowSet requires newer macOS SDK declarations")
                return
            if build.returncode:
                print(build.stdout)
                build.check_returncode()
            subprocess.run([output], cwd=root, check=True, timeout=30)
            print(name, "passed", flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
