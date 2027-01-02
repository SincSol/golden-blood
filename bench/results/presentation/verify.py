"""Replay the saved summaries through the same checks as their source jobs."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "bench/runtime"))
import desktop_pair
from workers import violations
sys.path.insert(0, str(ROOT / "adapters/blood_ui/web"))
import compare as browser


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
    controls = {"windows-initial", "windows-lazy", "windows-before-inline",
                "macos-initial", "macos-repeat", "macos-dispatch", "macos-queue"}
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
    worker_checkpoints()
    for target in ("chrome", "linux", "macos-initial", "macos-repeat", "macos-dispatch",
                   "macos-queue", "windows-initial", "windows-lazy", "windows",
                   "macos-lazy", "windows-before-inline", "macos-inline",
                   "linux-inline", "windows-inline"):
        verify(target)
