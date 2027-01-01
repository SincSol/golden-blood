"""Link the counter archive to the pinned iOS controller. Never install or sign."""
from pathlib import Path
import subprocess
import shutil
import sys
import tempfile

from check import pinned
from unsigned import UI, link

ROOT = Path(__file__).resolve().parents[3]
EXAMPLE = ROOT / "examples/counter/ios"


def stage(source, root):
    for folder in ("std", "pkg"):
        shutil.copytree(source / folder, root / folder)
    (root / "workspace.blood").write_text('Workspace { members: ["std", "pkg/**", "apps/*"] }\n')
    for name, folder in (("logic", "examples/counter/logic"), ("golden", "pkg/golden"),
                         ("port", "adapters/contract"), ("lifetime", "adapters/contract/lifetime"),
                         ("scene", "adapters/blood_ui/ios"), ("counter", "examples/counter/ios/surface")):
        dest = root / "apps" / name
        dest.mkdir(parents=True)
        for path in (ROOT / folder).glob("*.blood"):
            if not path.stem.endswith("_tests"):
                shutil.copyfile(path, dest / path.name)
    shutil.copyfile(EXAMPLE / "entry.blood", root / "apps/counter/entry.blood")
    subprocess.run(["blood", "check", "apps/counter/view.blood"], cwd=root, check=True)
    subprocess.run(["blood", "test", "apps/counter/view.blood"], cwd=root, check=True)


def build(source):
    pinned(source, "c28f09053cb2fdabfd3bd6ee6aa8222ad3614309")
    ui = source / "pkg/ui"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        stage(source, work)
        archive = work / "counter.a"
        subprocess.run(["blood", "build", "--dev", "--target", "ios-arm64",
                        "--emit", "staticlib", "--emit-header", work / "Counter.h",
                        "counter.ios", "-o", archive], cwd=work, check=True)
        cc = ["xcrun", "--sdk", "iphoneos", "clang", "-target", "arm64-apple-ios17.4",
              "-std=c23", "-fblocks", "-fobjc-arc", "-Wno-deprecated-declarations",
              "-I", work, "-I", ui / "ios", "-DEMBEDDED_CONTROLLER"]
        sources = [EXAMPLE / "SceneCounter.m", ui / "ios/BloodViewController.m",
                   ui / "mac/metal_mac.m", archive]
        exported = ["_gb_scene_" + name for name in ("open", "resume", "pause", "increment", "count", "drop")]
        exported.extend(["_gb_view_open", "_gb_view_close", "_gb_view_event"])
        link(cc, work / "scene-counter", sources, UI,
             [*exported, "_OBJC_CLASS_$_GBSceneCounter", "_OBJC_CLASS_$_BloodViewController"],
             ["_OBJC_CLASS_$_ZhScene", "_OBJC_CLASS_$_ZhAppDelegate"])


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve())
