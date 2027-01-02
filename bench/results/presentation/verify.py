"""Replay the saved summaries through the same checks as their source jobs."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "bench/runtime"))
import desktop_pair
import simulator_idle
import window_idle
import host_idle
from workers import violations
sys.path.insert(0, str(ROOT / "adapters/blood_ui/web"))
import compare as browser


def window_summary(rows):
    if len(rows) != 8:
        raise ValueError("Expected four Mac window pairs")
    result = {}
    for index, row in enumerate(rows):
        pair = index // 2
        lane = ("bare", "attached")[(index + pair) % 2]
        if row["pair"] != pair or row["lane"] != lane or row["idle_ns"] < 5_000_000_000:
            raise ValueError("Missing or mismatched Mac measurement")
        start, end = row["start"], row["end"]
        totals = result.setdefault(lane, dict(dev_bytes=row["dev_bytes"], max_end_rss=0,
                                              cpu_units=0, switches=0))
        if min(start["rss"], end["rss"], row["dev_bytes"]) <= 0 or totals["dev_bytes"] != row["dev_bytes"]:
            raise ValueError("Missing memory measurement or changed binary")
        totals["max_end_rss"] = max(totals["max_end_rss"], end["rss"])
        for field in ("cpu_units", "switches"):
            if end[field] < start[field]:
                raise ValueError("Process counter reset")
            totals[field] += end[field] - start[field]
    return result


def replay_loop():
    sys.path.insert(0, str(ROOT / "bench/loop"))
    from report import report
    folder = HERE.parent / "macos-arm64/lifecycle"
    for scale in ("small", "growth"):
        for step in ("check", "test", "build", "repeat/build", "repeat/reload"):
            sub, _, command = step.rpartition("/")
            path = folder / sub / f"{scale}-{command}.jsonl"
            result = report([json.loads(line) for line in path.read_text().splitlines()])
            expected = not (scale == "small" and step == "build")
            if (result["pairs"] != 30 or result["command"] != command or result["target"] != "macos"
                    or result["within_budget"] != expected):
                raise ValueError(f"Changed loop verdict or missing pairs in {path.name}")
            print(scale, step, result)


def replay_android():
    sys.path.insert(0, str(ROOT / "bench/hosts/android"))
    import results
    path = ROOT / "bench/hosts/android/api35.jsonl"
    summary = results.summarize([json.loads(line) for line in path.read_text().splitlines()])
    results.check(summary)
    print("Android API 35", summary)


def worker_checkpoints():
    for name, expected in (("scheduler", 6), ("joined", 1), ("reserved", 1), ("inline", 1)):
        rows = [json.loads(line) for line in (HERE / (name + ".jsonl")).read_text().splitlines()]
        sizes, baseline, checkpoint, final, verdict = rows
        if checkpoint["elapsed_ns"] < 600_000_000_000:
            raise ValueError("Short idle sample")
        for lane in ("bare", "burst"):
            start, end = baseline["settled"][lane], checkpoint["checkpoint"][lane]
            if baseline["before"][lane]["threads"] != 1 or end["threads"] != expected:
                raise ValueError("Unexpected thread count")
            if start != end or end["running"] != 0:
                raise ValueError("Idle counters changed")
        data = checkpoint["checkpoint"]
        binary = sizes["stripped_dev_bytes"]
        faults = violations(baseline["before"], baseline["settled"], data, binary)
        required = ["retained or active workers"] if name == "scheduler" else []
        if faults != required:
            raise ValueError(f"{name} expected {required}, observed {faults}")
        if final["elapsed_ns"] < 28_800_000_000_000 or final["elapsed_ns"] <= checkpoint["elapsed_ns"]:
            raise ValueError("Missing eight-hour observation")
        for lane in ("bare", "burst"):
            first, last = baseline["settled"][lane], final["end"][lane]
            if last["rss"] > first["rss"] or any(first[k] != last[k] for k in
                                                  ("cpu_units", "switches", "threads", "running")):
                raise ValueError(f"{name} idle drift in {lane}")
        observed = violations(baseline["before"], baseline["settled"], final["end"], binary)
        if observed != required or verdict != {"short_run": False, "observed_violations": observed}:
            raise ValueError(f"{name} eight-hour result disagrees with the saved verdict")
        print(name, "eight-hour RSS change", final["end"]["burst"]["rss"] - data["burst"]["rss"])
        print(name, "RSS delta", data["burst"]["rss"] - data["bare"]["rss"],
              "size delta", binary["burst"] - binary["bare"])


def verify(name):
    record = json.loads((HERE / (name + ".json")).read_text())
    gate = desktop_pair.check
    if name == "chrome":
        summary = browser.compare(record["pairs"], record["batches_ms"])
        gate = browser.check
    else:
        summary = desktop_pair.compare(record["pairs"])
    controls = {"windows-current-b", "windows-main", "windows-initial", "windows-lazy", "windows-before-inline",
                "macos-initial", "macos-repeat", "macos-dispatch", "macos-queue"}
    if name.startswith("windows-current-"):
        # Diagnostic only. The gate below must use the original, unadjusted frames.
        for lane in ("bare", "attached"):
            spans = []
            for pair in record["pairs"]:
                row = pair[lane]
                if len(row["frame_ns"]) != 12 or len(row["dispatch_ns"]) != 12:
                    raise ValueError("Missing Windows turn")
                for frame, call in zip(row["frame_ns"], row["dispatch_ns"]):
                    if not 0 <= call <= frame:
                        raise ValueError("Invalid Windows timing")
                    spans.append(frame - call)
            if sum(t > 16_666_667 for t in spans) != summary["late"][lane]:
                raise ValueError("Changed Windows dispatch attribution")
    if name.startswith("macos-"):
        for pair in record["pairs"]:
            for lane in ("bare", "attached"):
                if pair[lane]["frame_ns"][2] <= 16_666_667:
                    raise ValueError("Missing recorded fourth-presentation stall")
    try:
        gate(summary)
    except RuntimeError:
        if name not in controls:
            raise
    else:
        if name in controls:
            raise ValueError(f"The recorded {name} regression must fail")
    if summary != record["summary"]:
        raise ValueError("Summary changed for job " + str(record["job"]))
    print(name, summary)


if __name__ == "__main__":
    replay_loop()
    replay_android()
    simulator_idle.replay()
    window = window_summary([json.loads(line) for line in (HERE / "mac-window.jsonl").read_text().splitlines()])
    if window != {
        "bare": dict(dev_bytes=8532001, max_end_rss=96567296, cpu_units=60004, switches=53),
        "attached": dict(dev_bytes=8534129, max_end_rss=96780288, cpu_units=64089, switches=48),
    }:
        raise ValueError("Changed Mac window results")
    print("mac-window", window)
    worker_checkpoints()
    window_idle.replay()
    host_idle.replay()
    for target in ("chrome", "linux", "macos-initial", "macos-repeat", "macos-dispatch",
                   "macos-queue", "windows-initial", "windows-lazy", "windows",
                   "macos-lazy", "windows-before-inline", "windows-main", "macos-inline",
                   "linux-inline", "windows-inline", "windows-current-a", "windows-current-b"):
        verify(target)
