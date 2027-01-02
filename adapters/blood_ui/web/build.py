"""Stage pinned ui.web with its unmodified surface exports in an empty directory."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
source = Path(sys.argv[1]).resolve()
stage = Path(sys.argv[2]).resolve()
pin = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=source, text=True).strip()
if pin != "c28f09053cb2fdabfd3bd6ee6aa8222ad3614309":
    raise SystemExit("Expected Blood 0.0.30 source")
stage.mkdir()
members = ["std", "pkg/verify", "pkg/abi", "pkg/color", "pkg/gpu", "pkg/motion", "pkg/ui"]
for path in members:
    shutil.copytree(source / path, stage / path)
members += ["pkg/ui/" + child for child in ("tokens", "authority", "doc", "handoff", "render_plan", "web")]
members += ["pkg/preview", "logic"]
(stage / "workspace.blood").write_text("Workspace { members: " + json.dumps(members) + " }\n")
shutil.copytree(ROOT / "examples/counter/logic", stage / "logic")
subprocess.run([sys.executable, "-B", ROOT / "bench/hosts/logic_digest.py", stage / "logic"], check=True)
preview = stage / "pkg/preview"
preview.mkdir()
shutil.copyfile(source / "tools/ui-preview/frame.blood", preview / "frame.blood")
shutil.copyfile(ROOT / "examples/counter/web/view.blood", preview / "view.blood")
recipe = (source / "tools/ui-preview/package.blood").read_text()
if recipe.count("deps: [") != 1:
    raise SystemExit("Unknown preview recipe")
(preview / "package.blood").write_text(recipe.replace("deps: [", 'deps: [Dep { name: "counter.logic", caps: [] },'))
env = dict(os.environ, BLOOD_STD_STORE="0")
subprocess.run(["blood", "check", "pkg/preview/view.blood"], cwd=stage, env=env, check=True)
if len(sys.argv) == 3:
    subprocess.run(["blood", "build", "--dev", "--emit", "cdylib", "--target", "wasm32-unknown",
                    "preview", "-o", "surface.wasm"], cwd=stage, env=env, check=True)
    (stage / "pkg/ui/web/js/package.json").write_text('{"type":"module"}')
    subprocess.run(["node", ROOT / "adapters/blood_ui/web/test.mjs", stage], check=True)
