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


def install(root, archive=None):
    os_name = {"Darwin": "macos", "Linux": "linux", "Windows": "windows"}[platform.system()]
    cpu = platform.machine().lower().replace("amd64", "x86_64")
    host = f"{os_name}-{cpu}"
    suffix = "zip" if os_name == "windows" else "tar.gz"
    expected = DIGEST[host]
    dest = Path(tempfile.mkdtemp(dir=root, prefix="blood-"))
    if archive is None:
        filename = f"blood-{VERSION}-{host}.{suffix}"
        archive = dest / filename
        url = f"https://github.com/anomalyco/blood/releases/download/v{VERSION}/{filename}"
        subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", archive, url], check=True)
    digest = hashlib.sha256()
    with archive.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != expected:
        raise SystemExit(f"Unexpected Blood {VERSION} archive digest for {host}")
    subprocess.run(["tar", "-xf", archive, "-C", dest], check=True)
    binary, = dest.rglob("blood.exe" if os_name == "windows" else "blood")
    banner = subprocess.check_output([binary, "--version"], cwd=dest, text=True).strip()
    if not banner.startswith(f"blood {VERSION} "):
        raise SystemExit(f"Unexpected compiler version: {banner}")
    print(host, banner, expected)
    return binary.parent


if __name__ == "__main__":
    folder = install(os.environ["RUNNER_TEMP"], Path(sys.argv[1]) if len(sys.argv) == 2 else None)
    with open(os.environ["GITHUB_PATH"], "a", encoding="utf-8") as output:
        print(folder, file=output)
