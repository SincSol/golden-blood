"""Build a disposable POSIX receiver. No framework or UI code."""
import json
import os
from pathlib import Path
import platform
import select
import shutil
import subprocess

HERE = Path(__file__).resolve().parent


def pinned():
    version = subprocess.check_output(["blood", "--version"], text=True).strip()
    if not version.startswith("blood 0.0.30 "):
        raise RuntimeError("Expected Blood 0.0.30 for both host and image")
    print(version, flush=True)


def build(root, *args):
    subprocess.run(["blood", "build", "--dev", "--offline", *args], cwd=root,
                   env=dict(os.environ, BLOOD_CACHE_DIR=str(root.parent / "store"), BLOOD_JOBS="1"),
                   check=True, stdout=subprocess.DEVNULL, timeout=180)


def host(work):
    if platform.system() not in {"Darwin", "Linux"}:
        raise RuntimeError("GB731 POSIX probe unavailable. Use a fresh process.")
    root = work / "receiver"
    root.mkdir(exist_ok=True)
    for name in ("host.blood", "host.c"):
        if not (root / name).exists():
            shutil.copyfile(HERE / name, root / name)
    (root / "package.blood").write_text('''Package {
    name: "receiver"
    caps: []
    ffi: Ffi {
        symbols: ["fixture_serve"]
        common: Link { c_sources: ["host.c"] }
        linux: Link { libs: ["dl", "pthread"] }
    }
}
''')
    binary = work / "listen"
    build(root, "--export-rt", "receiver.main", "-o", binary)
    return binary


def image(root, package, name, entry="value", *, interface, manifests):
    ext = ".dylib" if platform.system() == "Darwin" else ".so"
    path = root.parent / (name + ext)
    build(root, "--emit", "dylib", "--state-type", package + ".State", package + "." + entry, "-o", path)
    sidecar = json.loads(Path(str(path) + ".state-abi.json").read_text())
    if sidecar.get("schema") != "blood.hot_state_abi.v3" or not sidecar.get("hash"):
        raise RuntimeError("GB732 Unknown state layout. Restart.")
    return path, sidecar["hash"], interface, manifests


class Receiver:
    def __init__(self, binary):
        self.process = subprocess.Popen([binary], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        cwd=binary.parent, text=True)
        self.generation = 0
        self.layout = None

    def send(self, artifact, expected, revision=1):
        path, layout, interface, manifests = artifact
        if self.generation:
            if self.interface != interface:
                raise ValueError("GB735 Changed export. Restart.")
            if self.manifests != manifests:
                raise ValueError("GB736 Changed manifest. Review permissions and restart.")
        self.interface, self.manifests = interface, manifests
        if self.layout is not None and self.layout != layout:
            raise ValueError("GB733 Changed state layout. Restart.")
        self.layout = layout
        self.generation += 1
        print(path, file=self.process.stdin, flush=True)
        if not select.select([self.process.stdout], [], [], 15)[0]:
            raise TimeoutError("GB734 No response from test host")
        response = self.process.stdout.readline().strip()
        if response != f"{revision} {self.generation} 7 {expected}":
            raise RuntimeError(f"Unexpected host reply {response!r} at generation {self.generation}")
        return response

    def __enter__(self):
        return self

    def __exit__(self, kind, *_):
        try:
            self.process.stdin.close()
            status = self.process.wait(timeout=15)
            if status and not kind:
                raise RuntimeError(f"Test host exited {status}")
        finally:
            if self.process.poll() is None:
                self.process.kill()
                self.process.wait()
            self.process.stdout.close()
