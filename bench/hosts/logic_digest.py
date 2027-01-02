"""Identify every Blood source and the manifest in a staged offline counter."""
import hashlib
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
LOGIC = "examples/counter/logic"


def sources(folder):
    return {p.name: p.read_bytes() for p in folder.glob("*.blood")}


def committed(revision="HEAD"):
    listing = subprocess.check_output(["git", "ls-tree", "--name-only", revision + ":" + LOGIC],
                                      cwd=ROOT, text=True)
    return {name: subprocess.check_output(["git", "show", f"{revision}:{LOGIC}/{name}"], cwd=ROOT)
            for name in listing.splitlines() if name.endswith(".blood")}


def verify(files, reference):
    if files != reference or not {"count.blood", "package.blood"} <= set(files):
        raise ValueError("Staged counter differs from the committed shared package")
    digest = hashlib.sha256()
    for name, data in sorted(files.items()):
        digest.update(name.encode() + b"\0")
        digest.update(len(data).to_bytes(8, "big"))
        digest.update(data)
    return digest.hexdigest()


def report(folder):
    files = sources(folder)
    print("Staged counter.logic package SHA-256", verify(files, committed()), flush=True)
    print("Staged count.blood SHA-256", hashlib.sha256(files["count.blood"]).hexdigest(), flush=True)


if __name__ == "__main__":
    report(Path(sys.argv[1]))
