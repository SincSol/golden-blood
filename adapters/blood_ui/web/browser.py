"""CI-only browser replay in an ephemeral Chrome profile and localhost origin."""
import functools
import http.server
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request

from compare import check as check_budget, compare

HERE = Path(__file__).resolve().parent


def until(read):
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        try:
            if value := read():
                return value
        except urllib.error.HTTPError:
            raise
        except urllib.error.URLError:
            pass
        time.sleep(.1)
    raise RuntimeError("Missing browser receipt")


def replay(base, url, profile):
    def request(path, data=None, method=None):
        body = json.dumps(data).encode() if data is not None else None
        req = urllib.request.Request(base + path, data=body, method=method,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                return json.load(response)["value"]
        except urllib.error.HTTPError as error:
            print(error.read().decode()[:300])
            raise

    until(lambda: request("/status")["ready"])
    session = request("/session", {"capabilities": {"alwaysMatch": {
        "browserName": "chrome", "goog:chromeOptions": {
            "args": ["--headless=new", "--disable-background-networking", "--user-data-dir=" + str(profile)]}
    }}})
    print("Chrome", session["capabilities"]["browserVersion"])
    root = "/session/" + session["sessionId"]

    def js(script):
        return request(root + "/execute/sync", {"script": script, "args": []})

    def check(count, restored=False):
        data = js("return window.probe?.read() ?? null")
        if not data or f"Count {count}" not in data["text"]:
            return None
        if data["live"] != 3:
            raise RuntimeError(data)
        if restored and data["marks"] != ["hide", "show"]:
            return None
        return data

    try:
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
    finally:
        request(root, method="DELETE")


def main(stage):
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise SystemExit("Requires isolated CI")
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
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=public)
        with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as httpd:
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
            with subprocess.Popen(["chromedriver", f"--port={port}"]) as driver:
                try:
                    replay(f"http://127.0.0.1:{port}",
                           f"http://127.0.0.1:{httpd.server_port}/adapters/blood_ui/web/browser.html",
                           Path(tmp) / "profile")
                finally:
                    driver.terminate()
                    httpd.shutdown()
                    thread.join(timeout=5)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
