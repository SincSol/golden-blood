"""Check the Blood workspace's UI boundary offline, including local test edges."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys


def package(*args, cwd):
    result = subprocess.run(
        ["blood", "pkg", *args, "--json"], cwd=cwd, capture_output=True, text=True,
        env={**os.environ, "BLOOD_OFFLINE": "1"},
    )
    payload = json.loads(result.stdout)
    if result.returncode or not payload["ok"]:
        raise ValueError(payload.get("error", "compiler failed"))
    if payload["command"] != args[0]:
        raise ValueError("unexpected compiler response")
    return payload


def ui_name(name):
    return re.match(r"^(?:ui|zrowui|raktui|blood_?ui)(?:[._-]|$)", name, re.I)


def presentation(directory):
    parts = Path(directory).parts
    return parts[:1] in {("adapters",), ("templates",), ("examples",)} and (
        parts[:2] != ("adapters", "contract")
    )


def inspect(root):
    graph = package("graph", cwd=root)
    if graph["schema_version"] != 1 or not graph["workspace"]:
        raise ValueError("expected Blood workspace graph v1")
    members = {m["name"]: m for m in graph["members"]}
    if "root_package" in graph:
        members[graph["root_package"]["name"]] = graph["root_package"]
    external = {}
    errors = []
    for start, member in members.items():
        directory = member["dir"]
        if presentation(directory) and not (start == "golden" or start.startswith("golden.plugin")):
            continue
        visited = set()
        pending = [(start, True, start)]
        while pending:
            name, local, path = pending.pop()
            if (name, local) in visited:
                continue
            visited.add((name, local))
            if ui_name(name):
                errors.append(f"GB710 forbidden UI dependency — {path}")
                continue
            if local:
                item = members[name]
                if name != start and presentation(item["dir"]):
                    errors.append(f"GB710 presentation dependency — {path} ({item['dir']})")
                    continue
                edges = item["deps"] + item["test_deps"]
            else:
                if name not in external:
                    external[name] = package("info", name, cwd=root)
                info = external[name]
                source = info["source"]
                repo = source.get("url", "").rstrip("/").split("/")[-1].removesuffix(".git")
                if ui_name(info["name"]) or ui_name(repo) or any(
                    ui_name(part) for part in Path(source.get("path", "")).parts
                ):
                    errors.append(f"GB710 external UI dependency — {path}")
                    continue
                # Tests of a fetched dependency are not part of the consumer's lock.
                edges = [{"name": dep, "kind": "locked"} for dep in info["deps"]]
            for edge in edges:
                alias = edge["name"]
                target = edge.get("target", alias)
                label = alias if target == alias else f"{alias} ({target})"
                route = f"{path} -> {label}"
                if ui_name(alias) or ui_name(target):
                    errors.append(f"GB710 forbidden UI dependency — {route}")
                elif edge["kind"] in {"workspace", "path"}:
                    if target in members:
                        pending.append((target, True, route))
                    elif alias != "std" or edge["kind"] != "workspace":
                        errors.append(f"GB711 unresolved local dependency — {route}")
                elif edge["kind"] in {"git", "blood", "locked"}:
                    pending.append((target, False, route))
                else:
                    errors.append(f"GB711 unknown edge — {route}")
    return sorted(errors)


if __name__ == "__main__":
    try:
        failures = inspect(Path.cwd())
    except (OSError, KeyError, TypeError, ValueError) as error:
        sys.exit(f"GB711 cannot inspect dependencies ({error}). Check the pin and package.lock.")
    if failures:
        sys.exit("\n".join(failures) + "\nMove UI dependencies to an adapter, template or example.")
    print("Blood workspace UI boundary passed")
