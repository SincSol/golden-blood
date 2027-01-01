"""Compile the original host objects and inventory owners without signing."""
import argparse
from collections import Counter
from pathlib import Path
import subprocess
import tempfile


def output(*args):
    return subprocess.check_output(args, text=True).strip()


def pinned(root, revision):
    if output("git", "-C", root, "rev-parse", "HEAD") != revision:
        raise SystemExit("Unexpected upstream revision")
    if output("git", "-C", root, "status", "--porcelain"):
        raise SystemExit("Use a clean checkout")


def inspect(source, work, expected):
    obj = work / (source.name + ".o")
    subprocess.run(["xcrun", "--sdk", "iphoneos", "clang", "-target", "arm64-apple-ios17.4",
                    "-std=c23", "-fblocks", "-fobjc-arc", "-DZH_USE_PUSH=1", "-c", source,
                    "-o", obj], check=True)
    if output("xcrun", "lipo", "-archs", obj) != "arm64":
        raise SystemExit("Wrong CPU architecture")
    names = Counter()
    for line in output("xcrun", "nm", obj).splitlines():
        fields = line.split(maxsplit=2)
        if len(fields) == 3 and fields[1] in {"t", "T", "S"}:
            names[fields[2]] += 1
    for name in expected:
        if names[name] != 1:
            raise SystemExit(f"Expected one {name} in {source.name}")
    print(source.name, "verified", len(expected), "definitions")
    return names


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("blood", type=Path)
    parser.add_argument("zrowui", type=Path)
    args = parser.parse_args()
    pinned(args.blood, "c28f09053cb2fdabfd3bd6ee6aa8222ad3614309")
    pinned(args.zrowui, "82a923a3f997e45214d17cb4e84adb0e420b96d8")
    host = args.zrowui / "pkg/host"
    print("iPhoneOS", output("xcrun", "--sdk", "iphoneos", "--show-sdk-version"))
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        controller = inspect(args.blood / "pkg/ui/ios/BloodViewController.m", work, [
            "_OBJC_CLASS_$_BloodViewController", "-[BloodViewController viewDidLoad]",
            "-[BloodSurface suspend:]", "-[BloodSurface resume:]", "-[BloodSurface dealloc]",
        ])
        app = inspect(host / "ios/host_ios.m", work, [
            "_main", "_OBJC_CLASS_$_ZhAppDelegate", "_OBJC_CLASS_$_ZhScene",
            "-[ZhScene scene:willConnectToSession:options:]", "-[ZhScene scene:openURLContexts:]",
            "-[ZhScene sceneDidEnterBackground:]", "-[ZhView keyboardMoves:]",
            "-[ZhView safeAreaInsetsDidChange]", "-[ZhView dealloc]",
            "-[ZhAppDelegate application:didReceiveRemoteNotification:fetchCompletionHandler:]",
        ])
        notices = inspect(host / "c/zh_apple_notices.m", work, [
            "_zh_apple_notices_start", "_OBJC_CLASS_$_ZhNotices",
            "-[ZhNotices userNotificationCenter:willPresentNotification:withCompletionHandler:]",
            "-[ZhNotices userNotificationCenter:didReceiveNotificationResponse:withCompletionHandler:]",
        ])
        if controller["_main"] or notices["_main"]:
            raise SystemExit("Unexpected process entry point")
        print("ZhScene disconnect handlers", app["-[ZhScene sceneDidDisconnect:]"])


if __name__ == "__main__":
    main()
