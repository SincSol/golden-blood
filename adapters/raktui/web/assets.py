"""Bind emitted assets to one locked toolkit. Recompute after any packaging move."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

source, stage, output = map(Path, sys.argv[1:4])


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def receipt():
    if digest(stage / "package.lock") != digest(source / "package.lock"):
        raise ValueError("GB636 Lock mismatch")
    expected = {p.name: digest(p) for p in (source / "web/js").glob("*.js")}
    actual = {p.name: digest(p) for p in (output / "js").iterdir()}
    if expected != actual or not {"host.js", "page.js"} <= actual.keys():
        raise ValueError("GB637 Wrong toolkit assets")
    return dict(lock=digest(stage / "package.lock"), js=actual,
                wasm=digest(output / "counter.wasm"), logic=digest(stage / "logic/count.blood"))


record = output / "receipt.json"
if sys.argv[4:] == ["emit"]:
    (output / "js").mkdir()
    for path in (source / "web/js").glob("*.js"):
        shutil.copyfile(path, output / "js" / path.name)
    record.write_text(json.dumps(receipt(), sort_keys=True))
elif sys.argv[4:] != ["verify"]:
    raise SystemExit("Expected emit or verify")
if json.loads(record.read_text()) != receipt():
    raise SystemExit("GB638 Changed browser artifact")
print("Pinned host, logic, lock and module matched")
