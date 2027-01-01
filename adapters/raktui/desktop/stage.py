"""Install the example into a new integration workspace, without changing partner files."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
source = Path(sys.argv[1]).resolve()
dest = Path(sys.argv[2]).resolve()
variant = sys.argv[3]
if sys.argv[4:] not in ([], ["--probe"]):
    raise SystemExit("GB635 Expected the default app or --probe")
if variant not in ("plain", "patched"):
    raise SystemExit("GB631 Select exactly one RaktUI root")
if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=source, text=True).strip() != "183d93c1fd254bd9915a28891b3c7313804e04cc":
    raise SystemExit("GB632 Unexpected RaktUI revision")
if subprocess.check_output(["git", "status", "--porcelain"], cwd=source):
    raise SystemExit("GB632 Expected a clean checkout")
base = source / "plain" if variant == "plain" else source
lock = (base / "package.lock").read_bytes()
identities = len(re.findall(rb'^\s*name: "ui"\s*$', lock, re.M))
if identities != int(variant == "plain"):
    raise SystemExit("GB633 Invalid number of locked ui dependencies")
shutil.copytree(base, dest, ignore=shutil.ignore_patterns(".git", "plain", ".blood"))
if variant == "plain":
    shutil.copytree(source / "assets", dest / "assets")
workspace = dest / "workspace.blood"
config = workspace.read_text()
if config.count("members: [") != 1:
    raise SystemExit("GB633 Unexpected workspace")
workspace.write_text(config.replace("members: [", 'members: ["logic", "application", '))
app = dest / "application"
app.mkdir()
shutil.copyfile(Path(__file__).parent / variant / "package.blood", app / "package.blood")
shutil.copyfile(ROOT / "examples/counter/raktui/main.blood", app / "main.blood")
shutil.copyfile(ROOT / "examples/counter/raktui/model.blood", app / "model.blood")
logic = ROOT / "examples/counter/logic"
shutil.copytree(logic, dest / "logic")
for path in logic.glob("*.blood"):
    if path.read_bytes() != (dest / "logic" / path.name).read_bytes():
        raise SystemExit("GB634 Logic differs")
print(variant, "one ui identity and unchanged logic")

if sys.argv[4:] == ["--probe"]:
    # Replace the app entry only in the throwaway probe workspace.
    contract = dest / "contract"
    contract.mkdir()
    for name in ("package.blood", "port.blood"):
        shutil.copyfile(ROOT / "adapters/contract" / name, contract / name)
    workspace.write_text(workspace.read_text().replace('members: [', 'members: ["contract", '))
    shutil.copyfile(ROOT / "examples/probes/blood_ui/worker.c", app / "worker.c")
    shutil.copyfile(Path(__file__).with_name("probe.blood"), app / "main.blood")
    manifest = app / "package.blood"
    manifest.write_text(manifest.read_text().replace("deps: [", '''ffi: Ffi {
        symbols: ["gb_probe_*"]
        common: Link { c_sources: ["worker.c"] }
    }
    deps: [
        Dep { name: "golden.contract" }'''))
