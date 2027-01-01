"""Exercise doctor in the install gap before the shared object exists."""
import json
import os
from pathlib import Path
import subprocess
import sys

if Path("/usr/local/lib/libwgpu_native.so").exists():
    raise SystemExit("Requires a clean runner before installing wgpu-native")
env = {k: v for k, v in os.environ.items() if k not in ("DISPLAY", "WAYLAND_DISPLAY")}
probe = subprocess.run([sys.argv[1], "doctor", "--target", "linux", "--json"],
                       env=env, text=True, capture_output=True, timeout=30)
data = json.loads(probe.stdout)
if (probe.returncode, data["code"], data["status"]) != (4, "GB223", 4) or "wgpu" not in data["fix"]:
    raise SystemExit(f"Unexpected missing-library result {data}")
print("Headless renderer preflight passed")
