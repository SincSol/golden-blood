"""Probe manifest authority in disposable workspaces using only local Git sources."""
import os
from pathlib import Path
import subprocess
import tempfile
import time


def run(directory, *args, expect=None):
    result = subprocess.run(args, cwd=directory, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, env={
        **os.environ, "BLOOD_PKG_ALLOW_LOCAL": "1",
        "BLOOD_CACHE_DIR": str(directory.parent / "stores"),
        "BLOOD_PKG_CACHE": str(directory.parent / "cache"),
        "GIT_ALLOW_PROTOCOL": "file",
    })
    if (expect is None and result.returncode) or (expect is not None and
            (not result.returncode or expect not in result.stdout)):
        raise RuntimeError(f"{args} exited {result.returncode}, expected {expect!r}\n{result.stdout}")
    return result.stdout.strip()


def member(parent, name, manifest, source):
    path = parent / name
    path.mkdir(exist_ok=True)
    (path / "package.blood").write_text(f'Package {{ name: "{name}", {manifest} }}\n')
    (path / "probe.blood").write_text(f"namespace {name}\n{source}\n")
    return path


def pin(path):
    run(path, "git", "init", "-q")
    run(path, "git", "add", "package.blood", "probe.blood")
    run(path, "git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
        "commit", "--no-gpg-sign", "-qm", "fixture")
    run(path, "git", "tag", "v1.0.0")
    return f'.Git {{ url: "{path.as_uri()}", tag: "v1.0.0" }}'


LEAF = 'caps: [.Env], ffi: Ffi { symbols: ["probe_callback"] }'
CODE = '@c_fn("probe_callback") pub fn native_entry() -> u64 { value() }\npub fn value() -> u64 { 42u64 }'
ACCESS = 'caps: [.Env], allow_ffi: true, allow_callbacks: ["probe_callback"]'


def verify(root):
    run(root, "blood", "pkg", "lock")
    run(root, "blood", "check", "--frozen")
    times = []
    for _ in range(5):
        start = time.perf_counter()
        run(root, "blood", "check", "--frozen")
        times.append(round(1000 * (time.perf_counter() - start), 1))
    print(root.name, "accepted, warm checks in ms", times)


def refuse(path, old, new, diagnostic):
    original = path.read_text()
    if original.count(old) != 1:
        raise ValueError(f"expected one occurrence of {old}")
    path.write_text(original.replace(old, new))
    try:
        cwd = path.parent
        if (cwd.parent / "workspace.blood").exists():
            cwd = cwd.parent
        run(cwd, "blood", "check", "--frozen", expect=diagnostic)
        print(path.parent.name, "refused", diagnostic)
    finally:
        path.write_text(original)


def probe(base):
    leaf = pin(member(base, "leaf", LEAF, CODE))
    relay = pin(member(base, "relay", 'caps: [.Env], deps: [Dep { name: "leaf", '
                       f'source: {leaf}, {ACCESS} }}]', "pub fn read() -> u64 { leaf.value() }"))
    root = base / "transitive"
    root.mkdir()
    grant = (f'Grant {{ via: ["relay", "leaf"], source: .Git '
             f'{{ url: "{(base / "leaf").as_uri()}" }}, {ACCESS} }}')
    manifest = root / "workspace.blood"
    manifest.write_text(
        f'Workspace {{ toolchain: "0.0.30", members: ["alpha", "beta"], grants: [{grant}] }}\n')
    for name in ("alpha", "beta"):
        member(root, name, f'caps: [.Env], deps: [Dep {{ name: "relay", source: {relay}, '
               'caps: [.Env] }]', "pub fn read() -> u64 { relay.read() }")
    verify(root)
    refuse(manifest, grant, "", "via relay -> leaf")
    refuse(manifest, ".Env", "", "capability Env beyond its root Grant")
    refuse(manifest, ACCESS, "caps: [.Env]", "allow_ffi beyond its root Grant")
    refuse(manifest, "allow_ffi: true, ", "", "only beside allow_ffi: true")
    refuse(manifest, 'allow_callbacks: ["probe_callback"]', 'allow_callbacks: []',
           "callback probe_callback beyond its root Grant")
    for name in ("alpha", "beta"):
        refuse(root / name / "package.blood", "caps: [.Env] }", "caps: [] }",
               "edge: capability Env")

    direct = member(base, "direct", f'caps: [.Env], deps: [Dep {{ name: "leaf", '
                    f'source: {leaf}, {ACCESS} }}]', "pub fn read() -> u64 { leaf.value() }")
    verify(direct)
    file = direct / "package.blood"
    refuse(file, ACCESS, "caps: [.Env]", "edge: allow_ffi")
    refuse(file, ACCESS, "caps: [.Env], allow_ffi: true", "edge: callback probe_callback")
    refuse(file, ACCESS, ACCESS.replace(".Env", ""), "capability Env")

    local = base / "local"
    local.mkdir()
    (local / "workspace.blood").write_text(
        'Workspace { toolchain: "0.0.30", members: ["leaf", "consumer", "borrowed"] }\n')
    member(local, "leaf", LEAF, CODE)
    client = member(local, "consumer", 'caps: [.Env], deps: [Dep { name: "leaf", caps: [.Env] }]',
                    "pub fn read() -> u64 { leaf.value() }")
    member(local, "borrowed", "caps: []",
           'pub fn present() -> bool needs { std.sys.Env } { '
           'std.sys.Env.var("GOLDEN_FIXTURE") is .Some(_) }')
    verify(local)
    refuse(client / "package.blood", "caps: [.Env] }", "caps: [] }", "requires capability .Env")
    refuse(client / "package.blood", 'name: "leaf", caps: [.Env]', f'name: "leaf", {ACCESS}',
           "only on an external")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        version = run(base, "blood", "--version")
        if not version.startswith("blood 0.0.30 "):
            raise RuntimeError(f"Expected Blood 0.0.30, found {version}")
        print(version)
        probe(base)
