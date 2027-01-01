"""Run offline Zroship fixture tests in an isolated two-package workspace."""
import argparse
import base64
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

PIN = "0f4a4646ea5a33c20a431193880a6e665561f1b7"
HERE = Path(__file__).resolve().parent


def replay(repo, root):
    root.mkdir()
    version = subprocess.check_output(["blood", "--version"], text=True).strip()
    print(version, flush=True)
    if not version.startswith("blood 0.0.28 "):
        raise SystemExit("Expected the Zroship pin, Blood 0.0.28")
    source = subprocess.check_output(["git", "--no-replace-objects", "archive", "--format=tar",
                                      PIN, "pkg/client", "pkg/patch"], cwd=repo)
    subprocess.run(["tar", "-xf", "-"], cwd=root, input=source, check=True)
    (root / "workspace.blood").write_text(
        'Workspace { toolchain: "0.0.28", members: ["pkg/patch", "pkg/client"] }\n')
    shutil.copyfile(HERE / "negative.blood", root / "pkg/patch/golden_tests.blood")
    shutil.copyfile(HERE / "envelope.blood", root / "pkg/client/golden_tests.blood")
    archive = bytearray((root / "pkg/patch/testdata/full.tar.zst").read_bytes())
    archive[len(archive) // 2] ^= 1
    (root / "changed.zst").write_bytes(archive)
    envelope = json.loads((root / "pkg/client/testdata/manifest.envelope.json").read_bytes())
    body = json.loads(base64.b64decode(envelope["payload"]))
    if body != {"schema": 1, "type": "manifest"}:
        raise SystemExit("Unexpected test manifest")
    body["schema"] = 2
    raw = json.dumps(body, separators=(",", ":")).encode()
    envelope["payload"] = base64.b64encode(raw).decode()
    (root / "changed.json").write_text(json.dumps(envelope, separators=(",", ":")))
    for path, case in [
        ("patch/compat_tests", "ZrowUI D6"),
        ("patch/golden_tests", "Golden archived payload"),
        ("client/policy_verify_tests", "envelope: fixtures"),
        ("client/golden_tests", "Golden stale test signature"),
        ("client/policy_verify_tests", "pointer, release and verified_selection"),
    ]:
        result = subprocess.run(["blood", "test", "--offline", "pkg/" + path + ".blood", "-k", case],
                                cwd=root, capture_output=True, text=True, timeout=180,
                                env=dict(os.environ, BLOOD_CACHE_DIR=str(root.parent / "cache"), BLOOD_JOBS="1"))
        output = result.stdout + result.stderr
        print(case, output.strip(), flush=True)
        if result.returncode or "executed=1 passed=1 failed=0 skipped=0 refused=0" not in output:
            raise SystemExit("Expected one executed test without skips or refusals")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    with tempfile.TemporaryDirectory() as scratch:
        replay(parser.parse_args().checkout, Path(scratch).resolve() / "app")
