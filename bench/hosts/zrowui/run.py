"""Stage two probes in a disposable checkout. Never alter the upstream source tree."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

import headless

PIN = "82a923a3f997e45214d17cb4e84adb0e420b96d8"
CANDIDATE = "7551bce07010544c372d83884d40560842f34341"
PROBES = Path(__file__).resolve().parents[3] / "examples/probes/zrowui"


def sdk_block(log):
    if (sys.platform == "darwin" and "NSViewCornerConfiguration" in log
            and "window_view.inc:110" in log and "window.m: clang exited 1" in log):
        return "macOS SDK lacks the corner configuration declarations"
    if (sys.platform == "win32" and "win_dwrite.c: clang exited 1" in log
            and "dwrite.h:" in log and "IDWriteFontFileLoader : public IUnknown" in log
            and "undeclared identifier 'static_cast'" in log):
        return "the installed Windows SDK exposes C++ DirectWrite declarations to the C shim"
    return None


def run(source, counter=False, native=False, measure=False):
    revision = CANDIDATE if native else PIN
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=source, text=True).strip() != revision:
        raise SystemExit("Expected zrowui at " + revision)
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=source):
        raise SystemExit("Expected a clean zrowui checkout")
    with tempfile.TemporaryDirectory() as work:
        root = Path(work) / "zrowui"
        shutil.copytree(source, root, ignore=shutil.ignore_patterns(".git"))
        config = root / "workspace.blood"
        config.write_text(config.read_text().replace("members: [",
                          'members: ["app/zlane_probe", "app/zloop_probe",', 1))
        for name, folder in [("zlane_probe", PROBES / "lane"), ("zloop_probe", PROBES)]:
            member = root / "app" / name
            member.mkdir()
            for file in folder.glob("*.blood"):
                shutil.copy(file, member)
        if counter:
            local = Path(__file__).resolve().parents[3]
            config.write_text(config.read_text().replace("members: [", 'members: ["app/contract", "app/logic",', 1))
            contract = root / "app/contract"
            contract.mkdir()
            for name in ("package.blood", "port.blood"):
                shutil.copyfile(local / "adapters/contract" / name, contract / name)
            shutil.copytree(local / "examples/counter/logic", root / "app/logic")
            if native:
                files = [local / "adapters/zrowui/desktop/package.blood", Path(__file__).with_name("native") / "main.blood"]
            else:
                files = (local / "adapters/zrowui/desktop").glob("*.blood")
            for file in files:
                shutil.copyfile(file, root / "app/zloop_probe" / file.name)
        lock = (root / "package.lock").read_bytes()
        subprocess.run(["blood", "pkg", "fetch"], cwd=root, check=True)
        if lock != (root / "package.lock").read_bytes():
            raise SystemExit("Partner lock changed")
        for name in ("zlane_probe", "zloop_probe"):
            subprocess.run(["blood", "check", "--frozen", f"app/{name}/main.blood"],
                           cwd=root, check=True)
            output = Path(work) / (name + (".exe" if os.name == "nt" else ""))
            cmd = ["blood", "build", "--dev", "--frozen", name + ".main", "-o", output]
            build = subprocess.run(cmd, cwd=root, text=True, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT)
            reason = sdk_block(build.stdout)
            if not native and build.returncode and name == "zloop_probe" and reason:
                print(build.stdout, flush=True)
                # Run the same headless model without the unused native window stack.
                ir = Path(work) / "probe-ir"
                subprocess.run(["blood", "build", "--dev", "--frozen", "--emit", "ir",
                                name + ".main", "-o", ir], cwd=root, check=True)
                headless.link(root, ir, output)
                subprocess.run([output], cwd=root, check=True, timeout=30)
                print("zloop_probe passed (headless link)", flush=True)
                message = f"Full window build blocked - {reason}. Headless WindowSet passed."
                print("::warning::" + message)
                if "GITHUB_STEP_SUMMARY" in os.environ:
                    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf8") as summary:
                        print(message, file=summary)
                return
            if build.returncode:
                print(build.stdout)
                build.check_returncode()
            subprocess.run([output], cwd=root, check=True, timeout=30)
            print(name, "passed", flush=True)
        if measure:
            import timing
            timing.run(root)


if __name__ == "__main__":
    measure = sys.argv[2:] == ["--timings"]
    if measure and os.environ.get("GOLDEN_RUNNER") != "github-hosted":
        raise SystemExit("Use an isolated hosted desktop for the 20 pairs")
    if not measure and sys.argv[2:] not in ([], ["--counter"], ["--native"]):
        raise SystemExit("Use --counter for 0.0.28 or --native for the 0.0.29 candidate")
    run(Path(sys.argv[1]).resolve(), bool(sys.argv[2:]), measure or sys.argv[2:] == ["--native"], measure)
