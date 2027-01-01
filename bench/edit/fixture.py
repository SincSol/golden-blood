"""Prepare deterministic local-only fixtures. Never called in a timed command."""
import json

SCALES = {"small": 5, "growth": 50}


def manifest(name, deps):
    refs = ", ".join('Dep { name: "' + d + '", caps: [] }' for d in deps)
    return 'Package { name: "' + name + '", caps: [], deps: [' + refs + '] }\n'


def prepare(root, scale):
    size = SCALES[scale]
    clients = [f"part{i}" for i in range(size - 4)]
    graph = {"spare": [], "leaf": [], "shared": [], **{c: ["shared"] for c in clients},
             "counter": ["leaf", *clients]}
    root.mkdir()
    (root / "workspace.blood").write_text(
        'Workspace { toolchain: "0.0.30", members: ' + json.dumps(list(graph)) + ' }\n')
    variants = {}
    for name, deps in graph.items():
        folder = root / name
        folder.mkdir()
        package = folder / "package.blood"
        package.write_text(manifest(name, deps))
        source = folder / "count.blood"
        lines = [f"namespace {name}"]
        if name == "counter":
            total = " + ".join(f"{d}.count()" for d in deps)
            lines += ["pub fn count() -> u64 { " + total + " }",
                      "pub fn main() -> u8 { if count() > 0 { 0 } else { 1 } }",
                      'test "counter advances" { assert count() > 0 }']
        elif name in clients:
            lines.append("pub fn count() -> u64 { shared.count() }")
        else:
            lines += ["pub struct State { pub value: u64 }",
                      "pub fn count() -> u64 { State { value: 1 }.value }"]
        if scale == "growth":
            # Public, typechecked, intentionally unreachable from main. Measures sparse edits.
            for i in range(2000 - len(lines)):
                lines.append(f"pub fn item_{i}(n: u64) -> u64 {{ n + {i} }}")
        text = "\n".join(lines) + "\n"
        source.write_text(text)
        if name in ("leaf", "shared"):
            changes = {
                "body": text.replace("value: 1", "value: 2"),
                "signature": text.replace("count()", "count(_step: u64 = 1)"),
                "type": text.replace("pub value: u64 }", "pub value: u64, pub extra: u64 = 0 }"),
            }
            for kind, edited in changes.items():
                variants[name, kind] = (source, text, edited)
            variants[name, "manifest"] = (package, manifest(name, []), manifest(name, ["spare"]))
    return variants
