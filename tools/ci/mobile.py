"""Cross-build the probe without signing. Verify architecture, entry point and OS floor."""
import argparse
import os
from pathlib import Path
import re
import struct
import subprocess
import tempfile

FIXTURE = Path(__file__).resolve().parents[2] / "bench/targets"
NDK = "27.3.13750724"


def output(*command):
    return subprocess.check_output(command, text=True)


def require(ok, diagnostic):
    if not ok:
        raise SystemExit(diagnostic)


def check_ios(archive):
    require(output("xcrun", "lipo", "-archs", archive).strip() == "arm64", "Expected only arm64")
    symbols = output("xcrun", "nm", "-gU", archive)
    require(len(re.findall(r"\bT _golden_probe$", symbols, re.M)) == 1, "Missing or duplicate export")
    metadata = output("xcrun", "otool", "-l", archive)
    versions = re.findall(r"^\s*minos\s+(\S+)", metadata, re.M)
    platforms = re.findall(r"^\s*platform\s+(\S+)", metadata, re.M)
    require(set(versions) == {"17.4"} and len(versions) == len(platforms),
            "Expected a 17.4 minimum on every object")
    require(all(p.lower() in {"2", "ios"} for p in platforms), "Expected iOS device objects")
    print(f"iOS arm64, {len(versions)} version records at 17.4, one golden_probe export")


def check_android(library):
    ndk = Path(os.environ["ANDROID_NDK_HOME"])
    require(f"Pkg.Revision = {NDK}" in (ndk / "source.properties").read_text(), "Wrong NDK revision")
    tools = ndk / "toolchains/llvm/prebuilt/linux-x86_64/bin"
    header = output(tools / "llvm-readelf", "-h", library)
    require(re.search(r"Machine:\s+AArch64", header) and re.search(r"Type:\s+DYN", header),
            "Expected an AArch64 shared library")
    symbols = output(tools / "llvm-nm", "-D", "--defined-only", library)
    require(len(re.findall(r"\bT golden_probe$", symbols, re.M)) == 1, "Missing or duplicate export")
    note = library.with_suffix(".note")
    subprocess.run([tools / "llvm-objcopy", "--dump-section", f".note.android.ident={note}",
                    library, library.with_suffix(".copy")], check=True)
    raw = note.read_bytes()
    require(len(raw) >= 24 and raw[12:20] == b"Android\0", "Missing Android identification note")
    api, = struct.unpack_from("<I", raw, 20)
    require(api == 28, f"Expected API 28, found {api}")
    print(f"Android arm64, API {api}, NDK {NDK}, one golden_probe export")


def build(platform, temp):
    ios = platform == "ios"
    path = temp / ("probe.a" if ios else "libprobe.so")
    wrong = "arm64-apple-ios17.3" if ios else "aarch64-unknown-linux-android27"
    args = ["blood", "build", "--dev", "--frozen", "--emit", "staticlib" if ios else "cdylib",
            "target_probe", "-o", path, "--target"]
    negative = subprocess.run([*args, wrong], cwd=FIXTURE, text=True, capture_output=True)
    message = negative.stdout + negative.stderr
    require(negative.returncode and wrong in message and not path.exists(),
            f"Expected rejection of {wrong}, got {message}")
    print(f"Rejected {wrong}")
    subprocess.run([*args, platform + "-arm64"], cwd=FIXTURE, check=True)
    inspect = check_ios if ios else check_android
    inspect(path)
    portable = temp / ("portable.a" if ios else "libportable.so")
    subprocess.run(["blood", "build", "--dev", "--frozen", "--emit",
                    "staticlib" if ios else "cdylib", "portable", "-o", portable,
                    "--target", platform + "-arm64"], cwd=FIXTURE.parents[1], check=True)
    inspect(portable)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("platform", choices=["ios", "android"])
    with tempfile.TemporaryDirectory() as directory:
        build(parser.parse_args().platform, Path(directory))
