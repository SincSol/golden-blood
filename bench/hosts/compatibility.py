"""Report only reviewed evidence for the exact host tuple."""
import json
from pathlib import Path
import re

FIELDS = ("variant", "target", "host", "compiler", "partner", "revision", "driver", "floor", "owner")
REQUIRED = {"build", "input", "shutdown", "conformance", "floor", "driver", "budgets", "blocking-ci"}
TARGETS = ("macos", "windows", "linux", "web", "ios", "android")
JOB = re.compile(r"https://github\.com/SincSol/golden-blood/actions/runs/[0-9]+/job/[0-9]+")


def level(row):
    identity = [row.get(key) for key in FIELDS]
    if row.get("target") not in TARGETS or not all(isinstance(v, str) and v.strip() for v in identity):
        return "planned"
    if any(not re.fullmatch("[0-9a-f]{40}", row[field]) for field in ("partner", "revision")):
        return "planned"
    receipts = row.get("evidence", [])
    if any(r.get("tuple") != identity or not JOB.fullmatch(r.get("job", "")) for r in receipts):
        return "planned"
    kinds = {r.get("kind") for r in receipts}
    if any(not isinstance(k, str) or k.startswith("failed-") for k in kinds):
        return "planned"
    if len(kinds) != len(receipts) or not REQUIRED <= kinds:
        return "planned"
    return "official" if row["owner"] == "SincSol/golden-blood" else "community"


def table(rows):
    cells = {}
    for row in rows:
        key = row["variant"], row["target"]
        if key in cells or key[1] not in TARGETS:
            raise ValueError("GB641 Duplicate or unsupported tuple")
        if any(not JOB.fullmatch(r["job"]) for r in row["evidence"]):
            raise ValueError("GB642 Expected a repository CI job")
        cells[key] = level(row)
    header = ["Variant | " + " | ".join(TARGETS), "---|" + "|".join(["---"] * len(TARGETS))]
    for name in sorted({key[0] for key in cells}):
        header.append(name + " | " + " | ".join(cells.get((name, t), "planned") for t in TARGETS))
    return "\n".join(header)


def catalog():
    return json.loads(Path(__file__).with_name("compatibility.json").read_text())


if __name__ == "__main__":
    print(table(catalog()))
