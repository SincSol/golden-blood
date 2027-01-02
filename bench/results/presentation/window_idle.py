"""Validate the observed processes. Never infer framework attribution from a delta."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOGIC = HERE.parents[2] / "examples/counter/logic/count.blood"
TARGETS = ("darwin", "linux", "win32")


def number(row, key, minimum=0):
    value = row.get(key)
    if type(value) is not int or value < minimum:
        raise ValueError(f"Missing or invalid {key}")
    return value


def summary(target, rows):
    if target not in TARGETS or len(rows) != 2:
        raise ValueError("Need a paired window run on one desktop")
    source = LOGIC.read_bytes().replace(b"\r\n", b"\n")
    # Windows collected at 6feeb79, before the checkout line ending pin.
    if target == "win32":
        source = source.replace(b"\n", b"\r\n")
    expected = hashlib.sha256(source).hexdigest()
    fields = ["cpu_ticks"]
    if target == "darwin":
        fields += ["package_wakes", "interrupt_wakes"]
    result = {}
    for lane, row in zip(("bare", "attached"), rows):
        if row.get("target") != target or row.get("lane") != lane or row.get("logic_sha256") != expected:
            raise ValueError("Mixed targets, lanes or logic")
        number(row, "elapsed_ns", 600_000_000_000)
        before, after = row["before"], row["after"]
        for key in fields:
            change = number(after, key) - number(before, key)
            if change < 0:
                raise ValueError("Counter moved backwards")
            result.setdefault(key, {})[lane] = change
        if target != "darwin":
            rate = number(before, "ticks_per_second", 1)
            if rate != number(after, "ticks_per_second", 1) or rate != result.setdefault("ticks_per_second", rate):
                raise ValueError("Incompatible CPU units")
        for sample in ("before", "after"):
            result.setdefault(sample + "_rss", {})[lane] = number(row[sample], "rss", 1)
        result.setdefault("stripped_dev_bytes", {})[lane] = number(row, "stripped_dev_bytes", 1)
    for field in ("before_rss", "after_rss", "stripped_dev_bytes"):
        result["added_" + field] = result[field]["attached"] - result[field]["bare"]
    return result


def check_cost(result):
    if max(result["added_before_rss"], result["added_after_rss"]) > 5_000_000:
        raise RuntimeError("Excess resident memory")
    if result["added_stripped_dev_bytes"] > 2_000_000:
        raise RuntimeError("Excess stripped executable size")


def replay():
    for target in TARGETS:
        record = json.loads((HERE / f"idle-{target}.json").read_text())
        result = summary(target, record["rows"])
        if result != record["summary"]:
            raise ValueError(f"Window report changed for {target}")
        check_cost(result)
        print(target, result)
