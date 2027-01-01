"""Serve a disposable test site on loopback and tear down its Chrome profile."""
import functools
import http.server
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.request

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


def session(base, url, profile, test, flags):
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
            "args": ["--headless=new", "--disable-background-networking", "--user-data-dir=" + str(profile), *flags]}
    }}})
    print("Chrome", session["capabilities"]["browserVersion"])
    root = "/session/" + session["sessionId"]

    def js(script):
        return request(root + "/execute/sync", {"script": script, "args": []})

    try:
        test(request, root, js, url)
    finally:
        request(root, method="DELETE")


def drive(public, entry, test, flags=()):
    if os.environ.get("GITHUB_ACTIONS") != "true":
        raise SystemExit("Requires isolated CI")
    with tempfile.TemporaryDirectory() as tmp:
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=public)
        with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as httpd:
            thread = threading.Thread(target=httpd.serve_forever, daemon=True)
            thread.start()
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
            with subprocess.Popen(["chromedriver", f"--port={port}"]) as driver:
                try:
                    session(f"http://127.0.0.1:{port}",
                           f"http://127.0.0.1:{httpd.server_port}{entry}",
                           Path(tmp) / "profile", test, flags)
                finally:
                    driver.terminate()
                    httpd.shutdown()
                    thread.join(timeout=5)
