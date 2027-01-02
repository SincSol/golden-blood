"""Install a digest-pinned Blood release into an ephemeral GitHub runner directory."""
import hashlib
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

VERSION = "0.0.30"
# From the release assets at https://github.com/anomalyco/blood/releases/tag/v0.0.30
DIGEST = {
    "macos-arm64": "302e8fa1c7cdf15822870f8c4577eb7fd1f4796f06beedba6f545f2ac55007ed",
    "linux-x86_64": "634709a5df3dcea0b6922ad6d48c426cfe92987f1457c4a13e678ab4915cf1ab",
    "windows-x86_64": "cd2afe5aeeb4a63d72cf7800b27bb349a99b069ddbae7592852778dbf9fddbec",
}


# The legacy zrowui and RaktUI probes share this compiler.
# https://github.com/anomalyco/blood/releases/tag/v0.0.28
PARTNER = {
    "macos-arm64": "67037f4b13d6e8eacfd9f320dac2a02f9f6fe393263bed06d02ba281db2d9ee1",
    "linux-x86_64": "6722f48ec0407017595c0539682077132385607710f1657e3766884a6483365b",
    "windows-x86_64": "096ab95093b94792736121437f43f5eed7a240d14030196c126db79dd1f6aa0b",
}


# Isolated desktop candidate. Release asset digests at
# https://github.com/anomalyco/blood/releases/tag/v0.0.29
DESKTOP = {
    "macos-arm64": "f9d08c66232ecf20ac9b57653e9556fd1f21e956e72cae2ba7cf829e303e7e86",
    "linux-x86_64": "9b79537d6096747979ea1d63d92a14aacd4a041ab8e1b4c6e8e74329ab421083",
    "windows-x86_64": "d171ec135ccffc0ef69a218c25bcb349578775ad614adc26799cbc832d1388bb",
}


def install(root, archive=None, *, partner=False, desktop=False):
    version = "0.0.28" if partner else VERSION
    os_name = {"Darwin": "macos", "Linux": "linux", "Windows": "windows"}[platform.system()]
    cpu = platform.machine().lower().replace("amd64", "x86_64")
    host = f"{os_name}-{cpu}"
    suffix = "zip" if os_name == "windows" else "tar.gz"
    expected = (PARTNER if partner else DIGEST)[host]
    if desktop:
        version, expected = "0.0.29", DESKTOP[host]
    dest = Path(tempfile.mkdtemp(dir=root, prefix="blood-"))
    if archive is None:
        filename = f"blood-{version}-{host}.{suffix}"
        archive = dest / filename
        url = f"https://github.com/anomalyco/blood/releases/download/v{version}/{filename}"
        subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", archive, url], check=True)
    digest = hashlib.sha256()
    with archive.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != expected:
        raise SystemExit(f"Unexpected Blood {version} archive digest for {host}")
    subprocess.run(["tar", "-xf", archive, "-C", dest], check=True)
    binary, = dest.rglob("blood.exe" if os_name == "windows" else "blood")
    banner = subprocess.check_output([binary, "--version"], cwd=dest, text=True).strip()
    if not banner.startswith(f"blood {version} "):
        raise SystemExit(f"Unexpected compiler version: {banner}")
    print(host, banner, expected)
    return binary.parent


if __name__ == "__main__":
    partner = sys.argv[1:] == ["--zrowui"]
    desktop = sys.argv[1:] == ["--zrowui-desktop"]
    local = Path(sys.argv[1]) if not (partner or desktop) and len(sys.argv) == 2 else None
    folder = install(os.environ["RUNNER_TEMP"], local, partner=partner, desktop=desktop)
    with open(os.environ["GITHUB_PATH"], "a", encoding="utf-8") as output:
        print(folder, file=output)
