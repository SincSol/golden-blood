"""Check the actual checkout twice, then reject an invalid workspace in isolation."""
import os
from pathlib import Path
import re
import subprocess
import tempfile
import sys

ROOT = Path(__file__).resolve().parents[2]


def check(root):
    return subprocess.run(["blood", "check", "--frozen"], cwd=root, text=True, capture_output=True)


def main():
    lock = (ROOT / "package.lock").read_bytes()
    with tempfile.TemporaryDirectory() as work:
        binary = Path(work) / ("probe.exe" if os.name == "nt" else "probe")
        for attempt in (1, 2):
            print(f"Workspace pass {attempt}", flush=True)
            subprocess.run(["blood", "check", "--frozen"], cwd=ROOT, check=True)
            subprocess.run(["blood", "lint"], cwd=ROOT, check=True)
            tests = subprocess.run(["blood", "test", "--frozen"], cwd=ROOT,
                                   check=True, text=True, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT)
            print(tests.stdout, flush=True)
            if attempt == 2 and not re.search(r"\bcached=[1-9]\d*", tests.stdout):
                raise SystemExit("Second pass did not reuse a test verdict")
            subprocess.run(["blood", "build", "--dev", "--frozen", "toolchain_probe.main",
                            "-o", binary], cwd=ROOT, check=True)
            subprocess.run([binary], cwd=work, check=True)
        app = Path(work) / ("portable.exe" if os.name == "nt" else "portable")
        subprocess.run(["blood", "build", "--dev", "--frozen", "portable.main", "-o", app],
                       cwd=ROOT, check=True)
        subprocess.run([app], cwd=work, check=True)
        cli = Path(work) / ("golden.exe" if os.name == "nt" else "golden")
        subprocess.run(["blood", "build", "--dev", "--frozen", "golden_cli.main", "-o", cli],
                       cwd=ROOT, check=True)
        subprocess.run([sys.executable, "-B", ROOT / "apps/golden-cli/new/test_new.py", cli], check=True)
        subprocess.run([sys.executable, "-B", ROOT / "apps/golden-cli/check/test_check.py", cli], check=True)
        subprocess.run([sys.executable, "-B", ROOT / "apps/golden-cli/targets/test_resolver.py", cli], check=True)
        if (ROOT / "package.lock").read_bytes() != lock:
            raise SystemExit("Frozen checks changed package.lock")

        # Use a passing control so missing SDKs or a bad pin cannot count as a rejection.
        root = Path(work) / "control"
        member = root / "member"
        member.mkdir(parents=True)
        (root / "workspace.blood").write_text('Workspace { members: ["member"] }\n')
        (root / "package.lock").write_bytes(b"Lock { deps: [] }\n")
        (member / "package.blood").write_text('Package { name: "member", caps: [] }\n')
        source = member / "main.blood"
        source.write_text("namespace member\npub fn probe() -> u64 { 42 }\n")
        check(root).check_returncode()
        source.write_text("namespace member\npub fn probe() -> u64 { missing_symbol() }\n")
        failure = check(root)
        if failure.returncode == 0 or "missing_symbol" not in failure.stdout + failure.stderr:
            raise SystemExit("Expected a diagnostic for missing_symbol")
        print("Broken member rejected")


if __name__ == "__main__":
    main()
