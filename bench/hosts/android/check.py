"""Read the pinned host contracts and inspect arm64 objects without packaging an app."""
import argparse
from collections import Counter
from pathlib import Path
import re
import subprocess
import tempfile


def output(*args):
    return subprocess.check_output(args, text=True)


def pinned(repo, revision):
    if output("git", "-C", repo, "rev-parse", "HEAD").strip() != revision:
        raise SystemExit("Unexpected upstream revision")
    if output("git", "-C", repo, "status", "--porcelain"):
        raise SystemExit("Use a clean upstream checkout")


def descriptor(kind):
    # Only the types in Host.java at the pinned revision. Reject unfamiliar types.
    if kind.endswith("[]"):
        return "[" + descriptor(kind[:-2])
    return {
        "void": "V", "int": "I", "long": "J", "byte": "B", "float": "F", "boolean": "Z",
        "Image": "Landroid/media/Image;", "Surface": "Landroid/view/Surface;",
        "HardwareBuffer": "Landroid/hardware/HardwareBuffer;", "ByteBuffer": "Ljava/nio/ByteBuffer;",
    }[kind]


def registrations(java, native):
    methods = re.findall(r"^\s*static native (\w+) (\w+)\(([^)]*)\);", java, re.M)
    expected = Counter()
    for result, name, parameters in methods:
        types = [p.strip().split()[0] for p in parameters.split(",") if p.strip()]
        signature = "(" + "".join(map(descriptor, types)) + ")" + descriptor(result)
        expected[name, signature] += 1
    actual = Counter(re.findall(r'\{\s*"(\w+)",\s*"([^"]+)",\s*\(void \*\)j_\w+\s*\}', native))
    if len(expected) != 19 or actual != expected or any(n != 1 for n in actual.values()):
        raise ValueError("JNI descriptor mismatch or duplicate registration")


def objects(ndk, sources):
    if "Pkg.Revision = 27.3.13750724" not in (ndk / "source.properties").read_text():
        raise SystemExit("Expected NDK r27d")
    tools = ndk / "toolchains/llvm/prebuilt/linux-x86_64/bin"
    entries = {"ANativeActivity_onCreate", "JNI_OnLoad"}
    with tempfile.TemporaryDirectory() as work:
        for source, expected in sources:
            obj = Path(work) / (source.stem + ".o")
            subprocess.run([tools / "aarch64-linux-android28-clang", "-std=c2x", "-fPIC",
                            "-fvisibility=hidden", "-c", source, "-o", obj], check=True)
            symbols = output(tools / "llvm-readelf", "-Ws", obj)
            found = []
            for row in symbols.splitlines():
                fields = row.split()
                if (len(fields) >= 8 and fields[3:6] == ["FUNC", "GLOBAL", "DEFAULT"]
                        and fields[6] != "UND" and fields[7] in entries):
                    found.append(fields[7])
            if found != [expected]:
                raise SystemExit(f"Expected only {expected} in {source.name}, got {found}")
            print(source.name, "defines", expected)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("blood", type=Path)
    parser.add_argument("zrowui", type=Path)
    parser.add_argument("--ndk", type=Path)
    args = parser.parse_args()
    pinned(args.blood, "c28f09053cb2fdabfd3bd6ee6aa8222ad3614309")
    pinned(args.zrowui, "82a923a3f997e45214d17cb4e84adb0e420b96d8")
    activity = args.blood / "pkg/ui/android/host/native_activity.c"
    host = args.zrowui / "pkg/host/android"
    native = host / "c/host_android.c"
    java = (host / "java/Host.java").read_text()
    registrations(java, native.read_text())
    try:
        registrations(java, native.read_text().replace('"(IFFF)V"', '"(IFF)V"'))
    except ValueError:
        print("19 JNI signatures matched and incorrect backMoves signature rejected")
    else:
        raise SystemExit("Bad descriptor accepted")
    if args.ndk:
        objects(args.ndk, [(activity, "ANativeActivity_onCreate"), (native, "JNI_OnLoad")])
    else:
        print("UNVERIFIED Android objects. Supply --ndk on Linux x64.")


if __name__ == "__main__":
    main()
