"""Replay the ten-minute mobile process and Chrome tree observations."""
import json

from window_idle import HERE, number


def compare(target, rows):
    if target not in ("chrome", "android") or len(rows) != 2:
        raise ValueError("Expected two observations from one host")
    samples = []
    for lane, row in zip(("bare", "attached"), rows):
        if row["lane"] != lane or number(row, "ticks_per_second", 1) != 100:
            raise ValueError("Changed lane order or clock rate")
        number(row, "elapsed_ns", 600_000_000_000)
        if target == "chrome":
            if number(row, "processes") != 11 or number(row, "module_bytes") != (2827 if lane == "attached" else 0):
                raise ValueError("Browser observation scope changed")
            start, end = number(row, "before_rss", 1), number(row, "after_rss", 1)
            cpu = number(row, "cpu_ticks")
        else:
            start, end = number(row["before"], "rss", 1), number(row["after"], "rss", 1)
            cpu = number(row["after"], "cpu_ticks") - number(row["before"], "cpu_ticks")
            if cpu < 0:
                raise ValueError("Android CPU counter reset")
        samples.append((start, end, cpu))
    bare, attached = samples
    return {"start_delta": attached[0] - bare[0], "end_delta": attached[1] - bare[1],
            "cpu_ms": [bare[2] * 10, attached[2] * 10]}


def check_workers(rows):
    if [row["lane"] for row in rows] != ["bare", "burst", "waiting"]:
        raise ValueError("Missing Windows burst or no-work control")
    for row in rows:
        number(row, "elapsed_ms", 5000)
        number(row, "rss", 1)
        for key in ("ready", "before", "settled", "final"):
            number(row, key, 1)
        if number(row, "new_after_work") or number(row, "cpu100ns"):
            raise ValueError("Unexpected new thread or CPU activity in the recorded sample")
    if rows[1]["rss"] - rows[0]["rss"] > 5_000_000:
        raise ValueError("Windows working set exceeded budget")


def load(name):
    return json.loads((HERE / f"idle-{name}.json").read_text())["rows"]


def chrome_memory(rows):
    result = compare("chrome", rows)
    for edge in ("before_memory", "after_memory"):
        bare, attached = [r[edge] for r in rows]
        for row in (bare, attached):
            if number(row, "renderers") != 3 or number(row, "unavailable") != 0:
                raise ValueError("Incomplete renderer comparison")
            if number(row, "renderer_pss", 1) > number(row, "tree_pss", 1):
                raise ValueError("Renderer contribution exceeds the whole tree")
        result[edge] = {key: attached[key] - bare[key] for key in ("tree_pss", "renderer_pss")}
    return result


def ios_memory(rows):
    if [r["lane"] for r in rows] != ["bare", "attached"]:
        raise ValueError("Invalid simulator pair")
    for row in rows:
        number(row, "elapsed_ns", 600_000_000_000)
        number(row, "executable_bytes", 1)
        for edge in ("before", "after"):
            number(row[edge], "rss", 1)
            number(row[edge], "footprint", 1)
        for key in ("package_wakes", "interrupt_wakes", "cpu_ticks"):
            if number(row["after"], key) < number(row["before"], key):
                raise ValueError("Simulator counter reset")
    bare, attached = rows
    result = {"added_bytes": attached["executable_bytes"] - bare["executable_bytes"]}
    for key in ("rss", "footprint"):
        result[key] = [attached[edge][key] - bare[edge][key] for edge in ("before", "after")]
    for key in ("package_wakes", "interrupt_wakes", "cpu_ticks"):
        result[key] = [row["after"][key] - row["before"][key] for row in rows]
    return result


def replay():
    ios = ios_memory(json.loads((HERE.parent / "ios/idle.json").read_text())["rows"])
    if ios != dict(added_bytes=3872, rss=[4898816, 46776320], footprint=[-16320, -65472],
                   package_wakes=[0, 0], interrupt_wakes=[0, 0], cpu_ticks=[307963, 0]):
        raise ValueError("Changed iOS process costs")
    print("iOS Simulator, over final RSS threshold", ios)
    chrome = chrome_memory(load("chrome-pss"))
    if chrome != dict(start_delta=28733440, end_delta=28782592, cpu_ms=[740, 680],
                      before_memory=dict(tree_pss=3645440, renderer_pss=-16224256),
                      after_memory=dict(tree_pss=2251776, renderer_pss=-16329728)):
        raise ValueError("Changed Chrome RSS or proportional cost")
    print("Chrome repeat, over RSS threshold", chrome)
    check_workers(load("windows-control"))
    expected = {
        "android": dict(start_delta=602112, end_delta=528384, cpu_ms=[10, 0]),
        "chrome": dict(start_delta=27484160, end_delta=27889664, cpu_ms=[700, 680]),
    }
    for name, reference in expected.items():
        result = compare(name, load(name))
        if result != reference:
            raise ValueError(f"Published {name} result changed")
        print(name, result, "over RSS threshold" if max(result["start_delta"], result["end_delta"]) > 5_000_000
              else "within RSS threshold")
