"""Verify exclusive bootstrap ownership in two unsigned link fixtures. Never install."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from check import output, pinned

HERE = Path(__file__).resolve().parent
LIB = "lib/arm64-v8a/libapp.so"
NATIVE = "android.app.NativeActivity"
JAVA = "dev.zrowui.host.HostActivity"
ENTRIES = {NATIVE: "ANativeActivity_onCreate", JAVA: "JNI_OnLoad"}


def run(*args):
    subprocess.run(args, check=True)


def compile_java(root, sdk, tools, folder):
    classes = folder / "classes"
    classes.mkdir()
    run("javac", "-source", "17", "-target", "17", "-classpath", sdk,
        "-d", classes, *sorted((root / "android/java").glob("*.java")))
    run(tools / "d8", "--min-api", "28", "--lib", sdk, "--output", folder,
        *sorted(classes.rglob("*.class")))
    dex = folder / "classes.dex"
    listing = output(tools / "dexdump", dex)
    for name in ("Host", "HostActivity", "HostView"):
        if f"'Ldev/zrowui/host/{name};'" not in listing:
            raise ValueError(f"Missing DEX class {name}")
    return dex


def package(activity, root, sdk, tools, folder, suffix=""):
    java = activity == JAVA
    metadata = '' if java else '<meta-data android:name="android.app.lib_name" android:value="app"/>'
    manifest = folder / "AndroidManifest.xml"
    manifest.write_text(f"""<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="org.goldenblood.probe.{'java' if java else 'nativehost'}{suffix}">
    <uses-sdk android:minSdkVersion="28" android:targetSdkVersion="36"/>
    <application android:hasCode="{str(java).lower()}">
        <activity android:name="{activity}" android:exported="true">
            {metadata}
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>
    </application>
</manifest>""")
    apk = folder / "shell.apk"
    resources = []
    if java:
        resources.append(folder / "resources.zip")
        run(tools / "aapt2", "compile", "--dir", root / "android/res", "-o", *resources)
        # Supply the one application resource normally emitted by mobile_glance.
        values = folder / "res/values"
        values.mkdir(parents=True)
        (values / "app.xml").write_text(
            '<resources><color name="zrowui_tint">@android:color/black</color></resources>')
        resources.append(folder / "app.zip")
        run(tools / "aapt2", "compile", "--dir", folder / "res", "-o", resources[-1])
    run(tools / "aapt2", "link", "-I", sdk, "--manifest", manifest, "-o", apk, *resources)
    if java:
        dex = compile_java(root, sdk, tools, folder)
        with ZipFile(apk, "a") as archive:
            archive.write(dex, "classes.dex")
    return apk


def require_owner(activity, symbols):
    if symbols != [ENTRIES[activity]]:
        raise ValueError(f"Wrong bootstrap for {activity}: {symbols}")


def inspect(apk, activity, tools, llvm):
    badging = output(tools / "aapt2", "dump", "badging", apk)
    if f"launchable-activity: name='{activity}'" not in badging:
        raise ValueError("Unexpected launch activity")
    with ZipFile(apk) as archive:
        names = archive.namelist()
        if [n for n in names if n.endswith(".so")] != [LIB]:
            raise ValueError("Unexpected native libraries")
        if [n for n in names if n.endswith(".dex")] != (["classes.dex"] if activity == JAVA else []):
            raise ValueError("Unexpected Java payload")
        data = archive.read(LIB)
    extracted = apk.parent / "extracted.so"
    extracted.write_bytes(data)
    listing = output(llvm / "llvm-nm", "-D", "--defined-only", extracted)
    symbols = [s.split()[-1] for s in listing.splitlines() if s.split() and s.split()[-1] in ENTRIES.values()]
    require_owner(activity, symbols)
    for invalid in ([], list(ENTRIES.values()), symbols):
        try:
            require_owner(JAVA if activity == NATIVE else NATIVE, invalid)
        except ValueError:
            continue
        raise RuntimeError("Accepted missing, mixed or swapped host ownership")
    print(activity, symbols[0], len(data), "native bytes, 3 invalid ownership controls rejected")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("blood", type=Path)
    parser.add_argument("zrowui", type=Path)
    parser.add_argument("--sdk", type=Path, required=True)
    args = parser.parse_args()
    pinned(args.blood, "c28f09053cb2fdabfd3bd6ee6aa8222ad3614309")
    pinned(args.zrowui, "82a923a3f997e45214d17cb4e84adb0e420b96d8")
    llvm = args.sdk / "ndk/27.3.13750724/toolchains/llvm/prebuilt/linux-x86_64/bin"
    tools = args.sdk / "build-tools/36.0.0"
    sdk = args.sdk / "platforms/android-36/android.jar"
    blood = args.blood / "pkg/ui/android"
    z = args.zrowui / "pkg/host"
    sources = {
        NATIVE: ["-DNATIVE_ACTIVITY", "-I", blood, blood / "host/native_activity.c"],
        JAVA: [z / "android/c/host_android.c", z / "c/zh_core.c",
               z / "c/zh_motion.c", z / "c/zh_cpu_boot.c"],
    }
    for activity, inputs in sources.items():
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            lib = folder / "libapp.so"
            run(llvm / "aarch64-linux-android28-clang", "-std=c2x", "-shared", "-fPIC",
                "-fvisibility=hidden", "-Wl,--no-undefined", *inputs, HERE / "link_fixture.c",
                "-landroid", "-llog", "-lm", "-ldl", "-o", lib)
            apk = package(activity, z, sdk, tools, folder)
            with ZipFile(apk, "a") as archive:
                archive.write(lib, LIB)
            inspect(apk, activity, tools, llvm)


if __name__ == "__main__":
    main()
