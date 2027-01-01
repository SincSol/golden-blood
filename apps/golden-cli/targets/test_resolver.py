"""Confirm unsupported selections fail identically without a compiler on PATH."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main(binary):
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, PATH=tmp)
        for flags in [
            ["--ui", "raktui", "--target", "ios"],
            ["--ui", "blood-ui", "--target", "android"],
            ["--ui", "zrowui", "--target", "web"],
            ["--ui", "blood-ui", "--target", "windows", "--plugin", "tray"],
        ]:
            events = []
            for command in [["new", "app"], ["doctor"], ["build", "--dev"]]:
                run = subprocess.run([binary, *command, *flags, "--json"], env=env,
                                     capture_output=True, cwd=tmp, timeout=20, text=True)
                data = json.loads(run.stdout)
                assert run.returncode == data["status"] == 2 and data["code"] == "GB202", data
                assert "blood-ui" in data["fix"] and "linux" in data["fix"]
                events.append(data)
            assert events[0] == events[1] == events[2]
            assert not (Path(tmp) / "app").exists()
        print("Shared new, doctor and build refusals agree without a compiler")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
