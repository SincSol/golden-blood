"""Check process ownership in unsigned, non-runnable iOS link fixtures."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from check import output, pinned

FIXTURE = Path(__file__).with_name("link_fixture.c")
COMMON = "Foundation UIKit QuartzCore Security UniformTypeIdentifiers CoreGraphics CoreText Metal"
UI = COMMON + " CoreVideo ImageIO IOSurface"
ZROW = COMMON + " UserNotifications LocalAuthentication PhotosUI Network"


def link(cc, path, sources, frameworks, expected, absent, entry=FIXTURE):
    flags = [item for name in frameworks.split() for item in ("-framework", name)]
    subprocess.run([*cc, "-Wl,-no_adhoc_codesign", *sources, entry, *flags, "-o", path], check=True)
    if "LC_CODE_SIGNATURE" in output("xcrun", "otool", "-l", path):
        raise ValueError("Unexpected code signature")
    names = output("xcrun", "nm", "-jU", path).splitlines()
    for symbol in ["_main", *expected]:
        if names.count(symbol) != 1:
            raise ValueError(f"Expected a single {symbol}")
    if set(absent).intersection(names):
        raise ValueError("Mixed host owners")
    print(path.name, "unsigned, one entry point,", len(expected), "owner checks")


def reject_second_main(cc, folder, partner):
    extra = folder / "embedding.o"
    subprocess.run([*cc, "-DEMBEDDED_CONTROLLER", "-c", FIXTURE, "-o", extra], check=True)
    flags = [item for name in ZROW.split() for item in ("-framework", name)]
    result = subprocess.run([*cc, "-Wl,-no_adhoc_codesign", *partner, FIXTURE, extra,
                             *flags, "-o", folder / "invalid"], capture_output=True, text=True)
    if not result.returncode or "duplicate symbol" not in result.stderr or "_main" not in result.stderr:
        raise ValueError("Expected rejection of the second main function")
    print("Duplicate application entry rejected")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("blood", type=Path)
    parser.add_argument("zrowui", type=Path)
    args = parser.parse_args()
    pinned(args.blood, "c28f09053cb2fdabfd3bd6ee6aa8222ad3614309")
    pinned(args.zrowui, "82a923a3f997e45214d17cb4e84adb0e420b96d8")
    ui = args.blood / "pkg/ui"
    host = args.zrowui / "pkg/host"
    controller = ["-DEMBEDDED_CONTROLLER", ui / "ios/BloodViewController.m", ui / "mac/metal_mac.m"]
    partner = ["-DZH_BUILDER", "-DZH_USE_PUSH=1",
               *sorted(p for p in (host / "ios").glob("*_ios.m") if not p.name.endswith("_test_ios.m")),
               *sorted((host / "c").glob("zh_apple*.m")),
               *sorted((host / "c").glob("zh_*.c"))]
    blood_classes = ["_OBJC_CLASS_$_BloodViewController", "_OBJC_CLASS_$_BloodSurface"]
    partner_classes = ["_OBJC_CLASS_$_ZhScene", "_OBJC_CLASS_$_ZhAppDelegate", "_OBJC_CLASS_$_ZhNotices"]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for sdk, suffix in [("iphoneos", ""), ("iphonesimulator", "-simulator")]:
            print(sdk, output("xcrun", "--sdk", sdk, "--show-sdk-version"))
            cc = ["xcrun", "--sdk", sdk, "clang", "-target", "arm64-apple-ios17.4" + suffix,
                  "-std=c23", "-fblocks", "-fobjc-arc", "-Wno-deprecated-declarations"]
            link(cc, folder / "controller", controller, UI, blood_classes, partner_classes)
            link(cc, folder / "partner", partner, ZROW, partner_classes, blood_classes)
            reject_second_main(cc, folder, partner)


if __name__ == "__main__":
    main()
