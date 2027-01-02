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


def proportional(path):
    try:
        lines = (path / "smaps_rollup").read_text().splitlines()
    except PermissionError:
        # Keep the sandbox intact. A missing value is never zero.
        return None
    values = [line.split() for line in lines if line.startswith("Pss:")]
    if len(values) != 1 or len(values[0]) != 3 or values[0][2] != "kB" or not values[0][1].isdigit():
        raise ValueError("Invalid proportional memory counter")
    return int(values[0][1]) * 1024


def is_renderer(path):
    # Chrome can rewrite argv as one space-separated process title after forking.
    # Do not retain command lines, thread names or PIDs in the measurement.
    words = (path / "cmdline").read_bytes().replace(b"\0", b" ").split()
    return b"--type=renderer" in words or (path / "comm").read_bytes().strip() == b"CrRendererMain"


def memory(samples, proc=Path("/proc")):
    # Classify only the isolated session's descendants. Retain aggregate bytes only.
    renderers = []
    total = []
    for (pid, identity), (_, rss) in samples.items():
        path = proc / str(pid)
        renderer = is_renderer(path)
        pss = proportional(path)
        if int((path / "stat").read_text().rsplit(")", 1)[1].split()[19]) != identity:
            raise ValueError("Changed process during memory snapshot")
        total.append(pss)
        if renderer:
            renderers.append((rss, pss))
    if not renderers:
        raise ValueError("No Chrome renderer observed")
    costs = [pss for _, pss in renderers]
    return dict(renderers=len(renderers), renderer_rss=sum(rss for rss, _ in renderers),
                renderer_pss=None if None in costs else sum(costs),
                tree_pss=None if None in total else sum(total), unavailable=total.count(None))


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
            before = memory(start)
            then = time.monotonic_ns()
            time.sleep(600)
            end = read_tree(os.getpid())
            summary = report(start, end, time.monotonic_ns() - then)
            after = memory(end)
            if before["renderers"] != after["renderers"]:
                raise ValueError("Renderer count changed during observation")
            summary.update(before_memory=before, after_memory=after)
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
