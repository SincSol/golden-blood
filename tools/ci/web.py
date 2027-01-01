"""Link the pinned Wasm probe and test its host boundary in a JS runtime."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def tool(variable, default):
    program = os.environ.get(variable, default)
    found = shutil.which(program)
    if not found:
        raise SystemExit(f"GB701 Missing {program}. Install clang-18 and lld-18 or set {variable}.")
    version = subprocess.check_output([found, "--version"], text=True).splitlines()[0]
    if "18.1.3" not in version.split():
        raise SystemExit(f"GB702 Expected LLVM 18.1.3 for {variable}, found {version}")
    print(found, version, flush=True)
    return found


def main():
    linker = tool("BLOOD_WASM_LD", "wasm-ld-18")
    compiler = tool("BLOOD_CC", "clang-18")
    targets = subprocess.check_output([compiler, "--print-targets"], text=True)
    if "wasm32" not in targets:
        raise SystemExit("GB703 Clang lacks wasm32. Set BLOOD_CC to a WebAssembly-capable Clang.")
    env = dict(os.environ, BLOOD_WASM_LD=linker, BLOOD_CC=compiler)
    with tempfile.TemporaryDirectory() as tmp:
        output = Path(tmp) / "probe.wasm"
        subprocess.run(["blood", "build", "--dev", "--frozen", "--emit", "cdylib",
                        "--target", "wasm32-unknown", "target_probe", "-o", output],
                       cwd=ROOT / "bench/targets", env=env, check=True)
        subprocess.run(["node", ROOT / "tools/ci/web.mjs", output], check=True)
        portable = Path(tmp) / "portable.wasm"
        subprocess.run(["blood", "build", "--dev", "--frozen", "--emit", "cdylib",
                        "--target", "wasm32-unknown", "portable", "-o", portable],
                       cwd=ROOT, env=env, check=True)
        subprocess.run(["node", ROOT / "tools/ci/web.mjs", portable], check=True)


if __name__ == "__main__":
    negative = subprocess.run([sys.executable, "-B", "-c", "import web; web.main()"],
                              cwd=Path(__file__).parent, capture_output=True, text=True,
                              env=dict(os.environ, BLOOD_WASM_LD="intentionally-missing-wasm-ld"))
    if not negative.returncode or "GB701" not in negative.stderr or "lld-18" not in negative.stderr:
        raise SystemExit("Missing-linker diagnostic did not fire")
    main()
