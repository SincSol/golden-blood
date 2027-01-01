"""Validate the published producer, reload and restart experiments before reporting p95."""
import csv
from collections import defaultdict
from pathlib import Path

from fixture import SCALES

BASE = Path(__file__).resolve().parents[1] / "results/macos-arm64/edit"


def check(path, kind):
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    groups = defaultdict(list)
    generations = defaultdict(int)
    for i, row in enumerate(rows, start=2):
        scale, node, phase = (row[k] for k in ("scale", "node", "phase"))
        index = int(row["index"])
        elapsed = int(row["elapsed_ns"])
        edited = phase == "warm" and node != "-"
        b = edited and index % 2 == 0
        valid = (scale in SCALES and row["revision"] == ("B" if b else "A") and
                 elapsed >= int(row.get("build_ns", 1)) > 0 and row.get("exit", "0") == "0")
        if kind == "native":
            stage = row["command"]
            if stage in {"restart", "build"}:
                valid &= row["observed"] == str(int(b))
            elif stage == "test":
                valid &= (row["passed"] == "1" and row["skipped"] == row["refused"] == "0"
                          and int(row["executed"]) + int(row["cached"]) == 1)
        else:
            stage = row.get("edit", "body")
            valid &= row["observed"] == row["expected"]
            if kind == "body":
                generations[scale] += 1
                valid &= (row["counter"] == "7" and row["host"] == "1"
                          and int(row["generation"]) == generations[scale])
        group = groups[scale, node, stage, phase]
        if not valid or index != len(group):
            raise ValueError(f"{path.name}:{i} invalid result or sequence")
        group.append(elapsed)

    for scale in SCALES:
        stages = [("-", "body" if kind == "body" else "control")]
        edits = ["body"] if kind == "body" else ["body", "type", "signature", "manifest"]
        if kind == "native":
            stages = []
            edits = ["check", "test", "build", "restart"]
        stages += [(node, edit) for node in ("leaf", "shared") for edit in edits]
        for node, stage in stages:
            if node == "-" or kind == "native":
                for phase, count in [("cold", 1), ("prime", 3)]:
                    if len(groups.pop((scale, node, stage, phase))) != count:
                        raise ValueError("Incomplete controls")
            for phase in (["unchanged", "warm"] if kind == "native" else ["warm"]):
                times = sorted(groups.pop((scale, node, stage, phase)))
                if len(times) != 30:
                    raise ValueError(f"Incomplete series for {scale} {node} {stage}")
                print(kind, scale, node, stage, phase, *(f"{times[i] / 1e6:.2f}" for i in (14, 28)))
    if groups:
        raise ValueError("Unexpected series")


if __name__ == "__main__":
    for kind in ["native", "body", "restart"]:
        check(BASE / (kind + ".csv"), kind)
