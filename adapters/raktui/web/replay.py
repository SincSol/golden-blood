"""Run the RaktUI fixture from verified output and a pinned, ephemeral asset tree."""
import json
from pathlib import Path
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ADAPTERS = HERE.parents[1]
sys.path.insert(0, str(ADAPTERS / "contract/browser"))
from chrome import drive, until
sys.path.insert(0, str(ADAPTERS / "blood_ui/web"))
from compare import check, compare


def replay(request, root, js, url):
    def read(expr):
        result = js("return {failure:window.failure, value:" + expr + "}")
        if result.get("failure"):
            raise RuntimeError(result["failure"])
        return result.get("value")

    def state():
        return read("window.probe?.read()")

    request(root + "/url", {"url": url + "?replay"})
    original = request(root + "/window")
    for index in range(2):
        start = until(state)
        if start["count"] != 0 or (index and start["freed"] != "1"):
            raise RuntimeError(start)
        request(root + "/actions", {"actions": [{
            "type": "pointer", "id": "click", "parameters": {"pointerType": "mouse"},
            "actions": [{"type": "pointerMove", "x": 240, "y": 160, "duration": 0},
                        {"type": "pointerDown", "button": 0}, {"type": "pointerUp", "button": 0}]
        }]})
        until(lambda: state()["count"] == 1)
        other = request(root + "/window/new", {"type": "tab"})["handle"]
        request(root + "/window", {"handle": other})
        request(root + "/window", method="DELETE")
        request(root + "/window", {"handle": original})
        until(lambda: state()["marks"] == ["hide", "show"])
        restored = state()
        if restored["count"] != 1 or restored["frames"] <= start["frames"] or read("window.probe.stale()"):
            raise RuntimeError(restored)
        print("Restored", index, restored, flush=True)
        if index == 0:
            request(root + "/refresh", {})
    js("import('./dispatch.mjs').then(m => window.samples = m.measure())")
    batches = until(lambda: read("window.samples"))
    print("Completion batches (ms)", batches, flush=True)
    if not read("window.probe.retire()"):
        raise RuntimeError("Page survived close")
    pairs = []
    for index in range(-1, 20):
        pair = {}
        for lane in (("bare", "attached") if index % 2 == 0 else ("attached", "bare")):
            request(root + "/url", {"url": url + "?" + lane})
            pair[lane] = until(lambda: read("window.receipt"))
            if pair[lane]["frames"] < 13:
                raise RuntimeError("Missing WebGL presentations")
        if index >= 0:
            print("RaktUI pair", index, json.dumps(pair), flush=True)
            pairs.append(pair)
    report = compare(pairs, batches)
    print("RaktUI summary", json.dumps(report), flush=True)
    check(report)


def main(source, output):
    sys.path.insert(0, str(source / "web"))
    import build
    with tempfile.TemporaryDirectory() as tmp:
        site = Path(tmp) / "public"
        build.around(site)
        for path in (output / "js").glob("*.js"):
            if path.read_bytes() != (site / "js" / path.name).read_bytes():
                raise ValueError("Host mismatch")
        shutil.copyfile(output / "counter.wasm", site / "counter.wasm")
        for path in (HERE / "counter.html", HERE / "counter.mjs", HERE / "attach.mjs",
                     HERE / "dispatch.mjs", ADAPTERS / "contract/browser/turn.mjs"):
            destination = site / "adapters" / path.relative_to(ADAPTERS)
            destination.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(path, destination)
        drive(site, "/adapters/raktui/web/counter.html", replay, ["--use-angle=swiftshader"])


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
