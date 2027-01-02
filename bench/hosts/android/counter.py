"""Stage the real NativeActivity and counter together in a temporary workspace."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from check import output, pinned
from unsigned import LIB, NATIVE, inspect, package
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[3]


def stage(source, root, desktop=False):
    pinned(source, "c28f09053cb2fdabfd3bd6ee6aa8222ad3614309")
    for folder in ("std", "pkg"):
        shutil.copytree(source / folder, root / folder)
    (root / "workspace.blood").write_text('Workspace { members: ["std", "pkg/**", "apps/*"] }\n')
    for name, folder in (("logic", "examples/counter/logic"), ("golden", "pkg/golden"),
                         ("port", "adapters/contract"), ("lifetime", "adapters/contract/lifetime"),
                         ("owner", "adapters/blood_ui/android"), ("counter", "examples/counter/android")):
        dest = root / "apps" / name
        dest.mkdir(parents=True)
        for path in (ROOT / folder).glob("*.blood"):
            if not path.stem.endswith("_tests"):
                shutil.copyfile(path, dest / path.name)
    app = root / "apps/counter"
    if desktop:
        manifest = app / "package.blood"
        manifest.write_text(manifest.read_text().split("        common: Link {")[0] + "    }\n}\n")
    else:
        ui = source / "pkg/ui"
        for name in ("ui_host_abi.h", "ui_host_abi_gen.h", "ui_clips.h", "ui_icons.h",
                     "ui_ime.h", "mac/ui_types.h", "android/AndroidApp.h"):
            (app / name).parent.mkdir(exist_ok=True)
            shutil.copyfile(ui / name, app / name)
        shutil.copytree(ui / "android/host", app / "android/host")
    subprocess.run(["blood", "check", "apps/counter/main.blood"], check=True, cwd=root)


def package_counter(root, sdk, work, suffix=""):
    llvm = sdk / "ndk/27.3.13750724/toolchains/llvm/prebuilt" / (
        "darwin-x86_64" if sys.platform == "darwin" else "linux-x86_64") / "bin"
    tools = sdk / "build-tools/36.0.0"
    library = work / "libapp.so"
    subprocess.run(["blood", "build", "--dev", "--target", "android-arm64", "--emit", "cdylib",
                    "counter.android", "-o", library], cwd=root, check=True)
    symbols = [line.split()[-1] for line in output(
        llvm / "llvm-nm", "-D", "--defined-only", library).splitlines() if line.strip()]
    for entry in ("open", "close", "event", "snapshot"):
        if symbols.count("blood_android_" + entry) != 1:
            raise ValueError("Missing or duplicate Android entry " + entry)
    apk = package(NATIVE, root, sdk / "platforms/android-36/android.jar", tools, work, suffix)
    with ZipFile(apk, "a") as archive:
        archive.write(library, LIB)
    inspect(apk, NATIVE, tools, llvm)
    return apk


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("Expected a Blood checkout and optionally the Android SDK")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "workspace"
        root.mkdir()
        desktop = len(sys.argv) == 2
        stage(Path(sys.argv[1]).resolve(), root, desktop)
        if desktop:
            subprocess.run(["blood", "test", "apps/counter/main.blood"], cwd=root, check=True)
        else:
            package_counter(root, Path(sys.argv[2]).resolve(), Path(tmp))
