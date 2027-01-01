"""Check one Android recreation scenario. Synthetic controls cannot prove device behavior."""
import argparse
from pathlib import Path
import re


def verify(lines):
    process = None
    active = None
    current = 0
    queued = {}
    seen = set()
    pending_back = None
    cancelled = responses = 0
    terminal = None
    stale_drop = delivered = new_intent = False
    for number, raw in enumerate(lines, 1):
        def require(condition):
            if not condition:
                raise ValueError(f"GB722 invalid Android transition at line {number}")

        fields = raw.split()
        require(len(fields) == 4)
        pid, action, owner, event = fields
        require(all(re.fullmatch("[0-9]{1,9}", token) for token in (pid, owner, event)))
        pid, owner, event = int(pid), int(owner), int(event)
        require(pid > 0)
        if action == "boot":
            require(process is None and number == 1 and owner == event == 0)
            process = pid
            continue
        require(pid == process)
        if action == "attach":
            require(active is None and owner == current + 1 and owner <= 2 and event == 0)
            active = current = owner
        elif action == "drop":
            require(active == 2 and owner == 1 and queued.get(event) == owner)
            del queued[event]
            stale_drop = True
        else:
            require(active is not None and owner == active)
            if action == "detach":
                require(event == 0 and pending_back is None)
                active = None
                continue
            require(event > 0)
            if action in ("queue", "intent", "back"):
                require(event not in seen)
                seen.add(event)
            if action == "queue":
                queued[event] = owner
            elif action == "result":
                require(queued.get(event) == owner)
                del queued[event]
                delivered |= active == 2
            elif action == "intent":
                require(active == 2 and not new_intent)
                new_intent = True
            elif action == "back":
                require(active == 2 and pending_back is None and not responses)
                pending_back = event
            elif action in ("cancel", "commit", "fallback"):
                require(pending_back == event)
                pending_back = None
                if action == "cancel":
                    require(cancelled == 0)
                    cancelled += 1
                else:
                    require(cancelled == 1)
                    terminal = action
                    responses += 1
            else:
                require(False)
    if (current != 2 or active is not None or queued or not stale_drop or not delivered or
            not new_intent or cancelled != 1 or responses != 1):
        raise ValueError("GB723 incomplete Activity replacement, service or back evidence")
    return terminal


def controls():
    good = """1 boot 0 0
1 attach 1 0
1 queue 1 1
1 detach 1 0
1 attach 2 0
1 drop 1 1
1 intent 2 2
1 queue 2 3
1 result 2 3
1 back 2 4
1 cancel 2 4
1 back 2 5
1 commit 2 5
1 detach 2 0"""
    for outcome in ("commit", "fallback"):
        if verify(good.replace("commit", outcome).splitlines()) != outcome:
            raise RuntimeError("Wrong terminal action")
    cases = [
        ("1 attach 2 0", "1 boot 0 0\n1 attach 2 0"),
        ("1 attach 2 0", "2 attach 2 0"),
        ("1 attach 2 0", "1 attach 1 0"),
        ("1 drop 1 1", "1 result 1 1"),
        ("1 drop 1 1", "1 result 2 1"),
        ("1 result 2 3", "1 result 2 3\n1 result 2 3"),
        ("1 cancel 2 4", "1 cancel 2 4\n1 commit 2 4"),
        ("1 commit 2 5", "1 commit 2 5\n1 fallback 2 5"),
        ("1 commit 2 5", "1 commit 2 4"),
        ("1 intent 2 2", "1 intent 2 url"),
        ("1 detach 2 0", ""),
        ("1 result 2 3\n", ""),
    ]
    for index, (old, new) in enumerate(cases):
        try:
            verify(good.replace(old, new).splitlines())
        except ValueError as error:
            if str(error).startswith("GB723" if index >= 10 else "GB722"):
                continue
            raise
        raise RuntimeError(f"Invalid control {index} accepted")
    print("Synthetic Android controls passed for app commit, system fallback and 12 invalid traces")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", type=Path)
    trace = parser.parse_args().trace
    if trace is None:
        controls()
    else:
        try:
            with trace.open(encoding="utf-8") as stream:
                print("Android trace terminal action", verify(stream))
        except ValueError as error:
            raise SystemExit(str(error))
