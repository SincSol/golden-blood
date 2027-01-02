"""Reuse the desktop submission timer with zrowui's native WindowWatch."""
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "runtime"))
import desktop_pair


def run(root):
    app = root / "app/zloop_probe"
    spec = (app / "package.blood").read_text()
    shutil.copyfile(HERE / "timing/scene.blood", app / "scene.blood")
    binaries = {}
    for lane in ("attached", "bare"):
        if lane == "bare":
            spec = spec.replace('        Dep { name: "golden.contract" }\n', '')
            if "golden." in spec:
                raise ValueError("Framework in bare control")
        (app / "package.blood").write_text(spec)
        shutil.copyfile(HERE / "timing" / (lane + ".blood"), app / "main.blood")
        binary = root.parent / (lane + (".exe" if os.name == "nt" else ""))
        subprocess.run(["blood", "check", "--frozen", "app/zloop_probe/main.blood"], cwd=root, check=True)
        subprocess.run(["blood", "build", "--dev", "--frozen", "zloop_probe.main", "-o", binary],
                       cwd=root, check=True)
        binaries[lane] = binary
    desktop_pair.run(binaries)
