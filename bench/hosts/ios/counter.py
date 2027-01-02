"""Link the counter archive to the pinned iOS controller. Never install or sign."""
from pathlib import Path
import argparse
import plistlib
import subprocess
import shutil
import tempfile

from check import pinned
from unsigned import UI, link

ROOT = Path(__file__).resolve().parents[3]
EXAMPLE = ROOT / "examples/counter/ios"


def stage(source, root, lane=None):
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
    entry = EXAMPLE / "entry.blood"
    manifest = root / "apps/counter/package.blood"
    if lane:
        shutil.copyfile(Path(__file__).with_name("step.blood"), root / "apps/counter/step.blood")
        manifest.write_text(manifest.read_text().replace("caps: []", "caps: [.Clock]"))
    if lane == "bare":
        entry = Path(__file__).with_name("bare.blood")
        original = manifest.read_text()
        if original.count('name: "golden.') != 2:
            raise ValueError("Unexpected simulator dependencies")
        manifest.write_text(original.replace('"golden.ios_counter"', '"counter.logic"').replace(
            '        Dep { name: "golden.contract" }', ''))
    shutil.copyfile(entry, root / "apps/counter/entry.blood")
    subprocess.run(["blood", "check", "apps/counter/view.blood"], cwd=root, check=True)
    subprocess.run(["blood", "test", "apps/counter/view.blood"], cwd=root, check=True)
    if lane:
        subprocess.run(["blood", "test", "apps/counter/step.blood"], cwd=root, check=True)


def simulator_app(folder, cc, sources, exported, lane=None):
    folder.mkdir()
    info = dict(CFBundleIdentifier="org.goldenblood.sceneprobe", CFBundleExecutable="GBProbe",
                CFBundleName="GBProbe", CFBundleVersion="1", CFBundleShortVersionString="1.0",
                CFBundlePackageType="APPL", MinimumOSVersion="17.4",
                CFBundleSupportedPlatforms=["iPhoneSimulator"], UIDeviceFamily=[1], UILaunchScreen={},
                UIApplicationSceneManifest=dict(UIApplicationSupportsMultipleScenes=False,
                    UISceneConfigurations=dict(UIWindowSceneSessionRoleApplication=[
                        dict(UISceneConfigurationName="Probe", UISceneDelegateClassName="ProbeScene")])))
    if lane:
        info["CFBundleIdentifier"] += "." + lane
        cc = [*cc, "-DGB_TIMING=1"]
        exported = [*exported, "_gb_scene_step"]
    (folder / "Info.plist").write_bytes(plistlib.dumps(info))
    link([*cc, "-I", EXAMPLE], folder / "GBProbe", sources, UI,
         [*exported, "_OBJC_CLASS_$_ProbeScene", "_OBJC_CLASS_$_ProbeApp"],
         ["_OBJC_CLASS_$_ZhScene", "_OBJC_CLASS_$_ZhAppDelegate"], Path(__file__).with_name("Timing.m" if lane else "Simulator.m"))


def build(source, simulator=None, lane=None):
    pinned(source, "c28f09053cb2fdabfd3bd6ee6aa8222ad3614309")
    ui = source / "pkg/ui"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        stage(source, work, lane)
        target = "ios-sim-arm64" if simulator else "ios-arm64"
        sdk = "iphonesimulator" if simulator else "iphoneos"
        triple = "arm64-apple-ios17.4" + ("-simulator" if simulator else "")
        archive = work / "counter.a"
        subprocess.run(["blood", "build", "--dev", "--target", target,
                        "--emit", "staticlib", "--emit-header", work / "Counter.h",
                        "counter.ios", "-o", archive], cwd=work, check=True)
        cc = ["xcrun", "--sdk", sdk, "clang", "-target", triple,
              "-std=c23", "-fblocks", "-fobjc-arc", "-Wno-deprecated-declarations",
              "-I", work, "-I", ui / "ios", "-DEMBEDDED_CONTROLLER"]
        sources = [EXAMPLE / "SceneCounter.m", ui / "ios/BloodViewController.m",
                   ui / "mac/metal_mac.m", archive]
        exported = ["_gb_scene_" + name for name in ("open", "resume", "pause", "increment", "count", "drop")]
        exported.extend(["_gb_view_open", "_gb_view_close", "_gb_view_event"])
        exported.extend(["_OBJC_CLASS_$_GBSceneCounter", "_OBJC_CLASS_$_BloodViewController"])
        if simulator:
            return simulator_app(simulator, cc, sources, exported, lane)
        link(cc, work / "scene-counter", sources, UI, exported,
             ["_OBJC_CLASS_$_ZhScene", "_OBJC_CLASS_$_ZhAppDelegate"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("blood", type=Path)
    parser.add_argument("--simulator", type=Path, help="New .app path for an unsigned arm64 test bundle")
    args = parser.parse_args()
    build(args.blood.resolve(), args.simulator)
