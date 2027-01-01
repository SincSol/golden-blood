"""Exercise five isolated edits against the same pinned compiler."""
from pathlib import Path
import tempfile
import time

from runtime import HERE, Receiver, host, image, pinned


def change(text, before, after):
    if text.count(before) != 1:
        raise ValueError("Expected exactly one edit site")
    return text.replace(before, after)


def replay(work):
    root = work / "sample"
    root.mkdir()
    source = root / "image.blood"
    original = (HERE / source.name).read_text()
    manifest = root / "package.blood"
    config = 'Package { name: "sample", caps: [], ffi: Ffi { symbols: ["fixture_value"] } }\n'
    manifest.write_text(config)
    source.write_text(original)
    binary = host(work)
    def compile_edit(name):
        declaration, = [line.split("{")[0] for line in source.read_text().splitlines()
                        if line.startswith("pub fn value(")]
        return image(root, "sample", name, interface=declaration, manifests=manifest.read_bytes())

    first = compile_edit("initial")
    with Receiver(binary) as session:
        print("initial", session.send(first, 8))
        for index in range(4):
            source.write_text(change(original, "n + 1", "n + 2") if index % 2 == 0 else original)
            start = time.perf_counter_ns()
            reply = session.send(compile_edit(f"body{index}"), 9 - index % 2)
            print("body", reply, "elapsed_ns", time.perf_counter_ns() - start)

        def reject(edit, code):
            candidate = compile_edit(edit)
            try:
                session.send(candidate, 8)
            except ValueError as error:
                if code not in str(error):
                    raise
                print(edit, error, "state hash equal", candidate[1] == first[1])
            else:
                raise RuntimeError(f"{edit} change was accepted")

        source.write_text(change(original, "pub counter: u64", "pub counter: u64, pub extra: u64"))
        reject("type", "GB733")
        source.write_text(change(original, "value(n: u64)", "value(n: u64, _extra: u64)"))
        reject("signature", "GB735")
        source.write_text(original)
        manifest.write_text(change(config, "caps: []", "caps: [.Env]"))
        reject("manifest", "GB736")
        manifest.write_text(config)
        print("retained original", session.send(first, 8))

    native = work / "receiver/host.c"
    native.write_text(change(native.read_text(), "host_revision = 1", "host_revision = 2"))
    with Receiver(host(work)) as restarted:
        print("native restart", restarted.send(first, 8, revision=2))


if __name__ == "__main__":
    pinned()
    with tempfile.TemporaryDirectory() as tmp:
        replay(Path(tmp).resolve())
