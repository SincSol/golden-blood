"""CI-only browser replay with the same driver as the partner hosts."""
import json
from pathlib import Path
import shutil
import sys
import tempfile

from compare import check as check_budget, compare

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "contract/browser"))
from chrome import drive, until


def replay(request, root, js, url):
    def check(count, restored=False):
        data = js("return window.probe?.read() ?? null")
        if not data or f"Count {count}" not in data["text"]:
            return None
        if data["live"] != 3:
            raise RuntimeError(data)
        if restored and data["marks"] != ["hide", "show"]:
            return None
        return data

    request(root + "/url", {"url": url})
    original = request(root + "/window")
    for index in range(2):
        start = until(lambda: check(0))
        if index == 1 and start["retired"] != "0":
            raise RuntimeError("Previous page retained listeners")
        js("window.probe.increment()")
        until(lambda: check(1))
        other = request(root + "/window/new", {"type": "tab"})["handle"]
        request(root + "/window", {"handle": other})
        request(root + "/window", {"handle": original})
        restored = until(lambda: check(1, True))
        if js("return window.probe.stale()"):
            raise RuntimeError("Old-generation wake succeeded")
        print("Browser load", index, restored, flush=True)
        if not index:
            request(root + "/refresh", {})

    js("import('./dispatch.mjs').then(m => window.batch = m.dispatchClock())")
    batches = until(lambda: js("return window.batch ?? null"))
    print("Completion batches (ms)", batches, flush=True)
    pairs = []
    for index in range(-1, 20):
        pair = {}
        order = ("bare", "attached") if index % 2 == 0 else ("attached", "bare")
        for lane in order:
            request(root + "/url", {"url": url.rsplit("/", 1)[0] + "/scene.html?" + lane})
            pair[lane] = until(lambda: js("return window.receipt ?? null"))
        if index >= 0:
            print("Browser pair", index, json.dumps(pair), flush=True)
            pairs.append(pair)
    summary = compare(pairs, batches)
    print("Browser comparison", json.dumps(summary), flush=True)
    check_budget(summary)


def main(stage, observe=None):
    with tempfile.TemporaryDirectory() as tmp:
        public = Path(tmp) / "site"
        dest = public / "adapters/blood_ui/web"
        dest.mkdir(parents=True)
        for name in ("browser.html", "attach.mjs", "scene.html", "dispatch.mjs"):
            shutil.copyfile(HERE / name, dest / name)
        contract = public / "adapters/contract/browser"
        contract.mkdir(parents=True)
        shutil.copyfile(HERE.parents[1] / "contract/browser/turn.mjs", contract / "turn.mjs")
        shutil.copytree(stage / "pkg/ui/web/js", public / "js")
        shutil.copyfile(stage / "surface.wasm", public / "surface.wasm")
        if observe is not None:
            observe(public)
        else:
            drive(public, "/adapters/blood_ui/web/browser.html", replay)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
