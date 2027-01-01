"""Local producer experiment. Print digests, leave no native outputs in the checkout."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile


def run(*args):
    return subprocess.check_output(args, text=True).strip()


def inventory(target, artifact, abi):
    data = artifact.read_bytes()
    if not data:
        raise SystemExit("Empty artifact")
    digest = hashlib.sha256(data).hexdigest()
    print(target, artifact.name, abi, len(data), digest)


def swift(work):
    src = work / "Entry.swift"
    src.write_text('@_cdecl("golden_value") public func value() -> Int32 { 42 }\n')
    for sdk, target in [("macosx", "arm64-apple-macosx15.0"), ("iphoneos", "arm64-apple-ios17.4")]:
        lib = work / f"lib{sdk}.a"
        run("xcrun", "--sdk", sdk, "swiftc", "-parse-as-library", "-emit-library", "-static",
            "-module-name", "Probe", "-module-cache-path", work / "swift-cache",
            "-target", target, "-sdk", run("xcrun", "--sdk", sdk, "--show-sdk-path"),
            src, "-o", lib)
        names = run("xcrun", "nm", "-gU", lib).splitlines()
        if (run("xcrun", "lipo", "-archs", lib) != "arm64" or
                sum(line.endswith(" T _golden_value") for line in names) != 1):
            raise SystemExit("Unexpected Swift archive ABI")
        inventory(target, lib, "golden_value()->int32")


def kotlin(work, compiler, d8):
    src = work / "Probe.kt"
    src.write_text("package sample\nobject Probe { @JvmStatic fun value(): Int = 42 }\n")
    jar = work / "probe.jar"
    run("bash", compiler, src, "-jvm-target", "1.8", "-d", jar)
    methods = run("javap", "-classpath", jar, "-s", "sample.Probe")
    if "static final int value();" not in methods or "descriptor: ()I" not in methods:
        raise SystemExit("Unexpected Kotlin descriptor")
    inventory("android-jvm", jar, "sample.Probe.value()I")
    run(d8, "--min-api", "28", "--output", work, jar)
    dex = work / "classes.dex"
    if not dex.read_bytes().startswith(b"dex\n"):
        raise SystemExit("Expected DEX output")
    inventory("android-api28", dex, "DEX")


def portable_c(work):
    src = work / "probe.c"
    src.write_text("int golden_value(void) { return 42; }\n")
    for target, magic in [
        ("x86_64-unknown-linux-gnu", b"\x7fELF"),
        ("aarch64-linux-android28", b"\x7fELF"),
        ("x86_64-pc-windows-msvc", b"\x64\x86"),
    ]:
        obj = work / "probe.o"
        run("clang", "-target", target, "-ffreestanding", "-c", src, "-o", obj)
        data = obj.read_bytes()
        if not data.startswith(magic) or b"golden_value" not in data:
            raise SystemExit(f"Unexpected object for {target}")
        if magic == b"\x7fELF":
            machine = 183 if target.startswith("aarch64") else 62
            if int.from_bytes(data[18:20], "little") != machine:
                raise SystemExit("Unexpected ELF machine")
        inventory(target, obj, "golden_value()->int")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--kotlinc", required=True)
    parser.add_argument("--d8", required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        swift(root)
        kotlin(root, args.kotlinc, args.d8)
        portable_c(root)
        host = Path(__file__).resolve().parents[2] / "tools/ci/web.mjs"
        inventory("web-host", host, "ES-module")
