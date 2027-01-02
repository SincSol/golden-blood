"""Observe two isolated, single-tab Chrome sessions on the Linux CI host."""
import json
import os
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "adapters/blood_ui/web"))
from browser import drive, main, until


def read_tree(pid, proc=Path("/proc")):
    # Only our driver and its descendants. Never enumerate unrelated tabs or processes.
    waiting, seen, samples = [pid], set(), {}
    while waiting:
        current = waiting.pop()
        if current in seen:
            continue
        seen.add(current)
        path = proc / str(current)
        if current != pid:
            fields = (path / "stat").read_text().rsplit(")", 1)[1].split()
            samples[current, int(fields[19])] = (int(fields[11]) + int(fields[12]),
                                                 int(fields[21]) * os.sysconf("SC_PAGE_SIZE"))
        for children in (path / "task").glob("*/children"):
            waiting.extend(map(int, children.read_text().split()))
    if len(samples) < 3:
        raise ValueError("Missing driver, browser or renderer")
    return samples


def report(start, end, elapsed):
    if elapsed < 600_000_000_000 or start.keys() != end.keys():
        raise ValueError("Short observation or changed Chrome process tree")
    if any(end[key][0] < row[0] for key, row in start.items()):
        raise ValueError("CPU counter moved backwards")
    return dict(elapsed_ns=elapsed, processes=len(start), ticks_per_second=os.sysconf("SC_CLK_TCK"),
                cpu_ticks=sum(end[k][0] - row[0] for k, row in start.items()),
                before_rss=sum(row[1] for row in start.values()), after_rss=sum(row[1] for row in end.values()))


def observe(public):
    for lane in ("bare", "attached"):
        def session(request, root, js, url):
            request(root + "/url", {"url": url})
            data = until(lambda: js("return window.receipt ?? null"))
            if data["lane"] != lane or "Count 12" not in data["text"]:
                raise ValueError("Missing active counter")
            # Leave the page untouched until after the last process snapshot.
            time.sleep(45)
            start = read_tree(os.getpid())
            then = time.monotonic_ns()
            time.sleep(600)
            end = read_tree(os.getpid())
            summary = report(start, end, time.monotonic_ns() - then)
            if not js("return !document.hidden && document.querySelector('output').textContent.includes('Count 12')"):
                raise ValueError("Lost foreground counter")
            js("window.closeCounter()")
            modules = ["adapters/blood_ui/web/attach.mjs", "adapters/contract/browser/turn.mjs"]
            size = sum((public / f).stat().st_size for f in modules) if lane == "attached" else 0
            print("Browser idle", json.dumps(dict(lane=lane, module_bytes=size, **summary)), flush=True)

        drive(public, f"/adapters/blood_ui/web/scene.html?{lane}#idle", session)


if __name__ == "__main__":
    if sys.platform != "linux" or os.environ.get("GOLDEN_RUNNER") != "github-hosted":
        raise SystemExit("Use the hosted Linux observation job")
    main(Path(sys.argv[1]), observe)
