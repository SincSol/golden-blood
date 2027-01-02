"""Build unsigned Android counter timing lanes. Never install or sign."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from counter import stage, package_counter

HERE = Path(__file__).resolve().parent


def build(source, sdk, dest):
    dest.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "workspace"
        root.mkdir()
        stage(source, root)
        app = root / "apps/counter"
        manifest = app / "package.blood"
        spec = manifest.read_text().replace('"android/host/native_activity.c"', '"timed.c"')
        spec = spec.replace('symbols: [', 'symbols: ["gb_step", ')
        spec = spec.replace("caps: []", "caps: [.Clock]")
        for name in ("step.blood", "timed.c"):
            shutil.copyfile(HERE / "frames" / name, app / name)
        for lane in ("attached", "bare"):
            work = Path(tmp) / lane
            work.mkdir()
            if lane == "bare":
                shutil.copyfile(HERE / "frames/bare.blood", app / "model.blood")
                spec = spec.replace('"golden.native_activity"', '"counter.logic"')
                spec = spec.replace('        Dep { name: "golden.contract" }\n', '')
                if "golden." in spec:
                    raise ValueError("Bare control imports the framework")
            manifest.write_text(spec)
            subprocess.run(["blood", "check", "apps/counter/main.blood"], cwd=root, check=True)
            apk = package_counter(root, sdk, work, "." + lane)
            shutil.copyfile(apk, dest / (lane + ".apk"))


if __name__ == "__main__":
    build(*(Path(p).resolve() for p in sys.argv[1:]))
