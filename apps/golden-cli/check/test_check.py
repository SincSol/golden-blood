"""Compare real scoped and full compiler verdicts on a dependency-free workspace."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def compare(cli, root, expected, *changes):
    run = subprocess.run([cli, "check", "--json", *changes], cwd=root,
                         text=True, capture_output=True, timeout=30)
    full = subprocess.run(["blood", "check", "--frozen"], cwd=root,
                          text=True, capture_output=True, timeout=30)
    data = json.loads(run.stdout)
    assert data["selection"] == expected, data
    assert run.returncode == data["status"] == int(bool(full.returncode)), data
    assert data["code"] == ("GB211" if full.returncode else "GB000")
    return run.returncode


def main(cli):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "workspace.blood").write_text('Workspace { toolchain: "0.0.30", members: ["presentation"] }')
        (root / "package.lock").write_text("Lock { deps: [] }")
        leaf = root / "presentation"
        leaf.mkdir()
        package = leaf / "package.blood"
        package.write_text('Package { name: "leaf", caps: [] }')
        path = "presentation/main.blood"
        (root / path).write_text("namespace leaf\npub fn value() -> u64 { 42 }\n")
        assert compare(cli, root, path, path) == 0
        assert compare(cli, root, "workspace", "unknown.blood") == 0
        assert compare(cli, root, "workspace", path, "workspace.blood") == 0
        (root / path).write_text("namespace leaf\npub fn value() -> u64 { missing() }\n")
        assert compare(cli, root, path, path) == 1
        assert compare(cli, root, "workspace", "--help") == 1
        (root / path).write_text("namespace leaf\npub fn value() -> u64 { 42 }\n")
        package.write_text("Package {")
        assert compare(cli, root, "workspace", "presentation/package.blood") == 1
        print("Six scoped and full verdicts agree")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
