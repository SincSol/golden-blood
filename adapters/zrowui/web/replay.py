"""Exercise the actual Wasm turn on an ephemeral Chrome origin."""
from pathlib import Path
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ADAPTERS = HERE.parents[1]
sys.path.insert(0, str(ADAPTERS / "contract/browser"))
from chrome import drive, until


def replay(request, root, js, url):
    def read():
        data = js("return {error:window.failure, result:window.probe?.read()}")
        if data.get("error"):
            raise RuntimeError(data["error"])
        return data.get("result") or {}

    request(root + "/url", {"url": url})
    original = request(root + "/window")
    for index in range(2):
        until(lambda: read().get("frames", 0) > 0)
        initial = read()
        if initial["buffers"] < 2:
            raise RuntimeError(initial)
        other = request(root + "/window/new", {"type": "tab"})["handle"]
        request(root + "/window", {"handle": other})
        request(root + "/window", method="DELETE")
        request(root + "/window", {"handle": original})
        until(lambda: read()["marks"] == ["hide", "show"] and read()["ticks"] > initial["ticks"])
        before = read()["frames"]
        if not js("return window.probe.resize()"):
            raise RuntimeError("Retired wake accepted or resize refused")
        until(lambda: read()["frames"] > before)
        print("WebGL handoff", index, read(), flush=True)
        if not js("return window.probe.retire()"):
            raise RuntimeError("Failed to detach")
        if index == 0:
            request(root + "/refresh", {})


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        site = Path(tmp)
        shutil.copyfile(sys.argv[1], site / "demo.wasm")
        for path in (HERE / "capture.html", HERE / "capture.mjs", HERE / "attach.mjs",
                     ADAPTERS / "contract/browser/turn.mjs"):
            dest = site / "adapters" / path.relative_to(ADAPTERS)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, dest)
        drive(site, "/adapters/zrowui/web/capture.html", replay, ["--use-angle=swiftshader"])
