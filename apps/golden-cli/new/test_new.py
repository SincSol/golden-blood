"""Run a built CLI against temporary destinations without fetching or launching a UI."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]


def call(binary, cwd, expected, *args):
    result = subprocess.run([binary, *args, "--json"], cwd=cwd,
                            env=dict(os.environ, GOLDEN_HOME=str(ROOT)),
                            capture_output=True, text=True, timeout=20)
    data = json.loads(result.stdout)
    if data["status"] != result.returncode or data["code"] != expected or not data["fix"]:
        raise AssertionError(data)
    return data


def main(binary):
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for target in ("macos", "linux", "windows"):
            dest = root / ("app " + target)
            args = ("new", dest, "--target", target, "--ui", "blood-ui")
            call(binary, root, "GB000", *args)
            assert (dest / "logic/count.blood").read_bytes() == (ROOT / "examples/counter/logic/count.blood").read_bytes()
            assert (dest / "package.lock").read_bytes() == (ROOT / "templates/counter/package.lock").read_bytes()
            config = (dest / "golden.toml").read_text()
            assert f'targets = ["{target}"]' in config and 'ui = "blood-ui"' in config
            (dest / "logic/count.blood").write_text("user change")
            call(binary, root, "GB203", *args)
            assert (dest / "logic/count.blood").read_text() == "user change"
        for target in ("web", "ios", "android", "unknown"):
            call(binary, root, "GB202", "new", "bad", "--ui", "blood-ui", "--target", target)
        call(binary, root, "GB201", "new", "bad", "--ui", "blood-ui")
        call(binary, root, "GB201", "new", "bad", "--target", "linux", "--target", "macos")
        call(binary, root, "GB202", "new", "bad", "--ui", "bloodui", "--target", "linux")
        assert not (root / "bad").exists()
        print("CLI starter, identical logic, overwrite refusal and unsupported selections passed")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
