"""Check a single scene's recreation trace. Self-tests are synthetic, never device evidence."""
import argparse
import re
from pathlib import Path


def verify(lines, *, scenario=False):
    current = 0
    attached = False
    delivered = set()
    completed = set()
    background = set()
    steps = iter(("cold", "handoff", "show", "hide", "warm", "handoff"))
    expected = next(steps)
    link = None
    seen = set()
    delayed = False
    for number, line in enumerate(lines, 1):
        def reject():
            raise ValueError(f"GB720 invalid scene transition on line {number}")

        fields = line.split()
        if len(fields) != 3 or not re.fullmatch(r"[1-9][0-9]{0,8}", fields[1]):
            reject()
        action, generation, event = fields
        if not re.fullmatch(r"-|[A-Za-z0-9_]{1,16}", event):
            reject()
        gen = int(generation)
        key = gen, event
        if action == "attach":
            valid = not attached and gen == current + 1 and event == "-"
            current, attached = gen, True
        elif action == "complete":
            # The delegate may owe the OS a completion after a view was retired.
            valid = key in delivered and key not in completed
            completed.add(key)
            delayed |= attached and gen == 1 and current == 2
        elif not attached or gen != current:
            valid = False
        elif scenario and action == expected:
            valid = gen == 1 and gen not in background
            if action in ("cold", "warm"):
                valid &= event != "-" and event not in seen
                link = event
                seen.add(event)
            elif action == "handoff":
                valid &= link == event
                link = None
            else:
                valid &= event == "-"
            expected = next(steps, None)
        elif action == "deliver":
            valid = event != "-" and key not in delivered
            if scenario:
                valid &= event not in seen and gen not in background
                seen.add(event)
            delivered.add(key)
        elif action == "background":
            valid = event == "-" and any(g == gen for g, _ in delivered - completed)
            if scenario:
                valid &= gen not in background
            background.add(gen)
        elif action == "detach":
            valid = event == "-"
            attached = False
        else:
            valid = False
        if not valid:
            reject()
    if scenario and (expected or current != 2 or 1 not in background or not delayed):
        raise ValueError("GB721 incomplete links, keyboard or delayed completion evidence")
    if current < 2 or attached or not background or delivered != completed or (
        {g for g, _ in delivered} != set(range(1, current + 1))
    ):
        raise ValueError("GB721 incomplete generations, background or notification completions")
    return len(delivered)


def controls():
    good = ["attach 1 -", "deliver 1 a", "background 1 -", "detach 1 -",
            "attach 2 -", "complete 1 a", "deliver 2 b", "complete 2 b", "detach 2 -"]
    if verify(good) != 2:
        raise SystemExit("Expected two completions")
    for invalid in (good[:-2] + good[-1:], good + ["complete 2 b"],
                    good[:5] + ["deliver 1 c"] + good[5:],
                    good[:3] + good[4:], good[:2] + good[3:], []):
        try:
            verify(invalid)
        except ValueError:
            continue
        raise SystemExit("Accepted invalid fixture")

    sequence = ["cold 1 c", "handoff 1 c", "show 1 -", "hide 1 -",
                "warm 1 d", "handoff 1 d"]
    full = good[:1] + sequence + good[1:]
    if verify(full, scenario=True) != 2:
        raise SystemExit("Expected two completions across replacement")
    invalid_scenarios = [
        (good, "GB721"),
        (full[:9] + ["deliver 1 e", "complete 1 e"] + full[9:], "GB720"),
        (full[:3] + full[2:], "GB720"),
        ([s.replace("handoff 1 d", "handoff 1 c") for s in full], "GB720"),
        ([s.replace("show 1", "show 2") for s in full], "GB720"),
        ([s for s in full if s != "hide 1 -"], "GB720"),
        ([s.replace("2 b", "2 a") for s in full], "GB720"),
        (full[:9] + ["complete 1 a"] + full[9:11] + full[12:], "GB721"),
        (["attach invalid_token -"] + full[1:], "GB720"),
        (["attach 1"] + full[1:], "GB720"),
        (["attach 1 - extra"] + full[1:], "GB720"),
        (full[:1] + ["cold 1 invalid_token://host"] + full[2:], "GB720"),
    ]
    for rows, code in invalid_scenarios:
        try:
            verify(rows, scenario=True)
        except ValueError as error:
            if str(error).startswith(code) and "invalid_token" not in str(error):
                continue
            raise
        raise SystemExit("Accepted incomplete or invalid scenario")
    print("Synthetic notification and scene checks passed with 18 negative controls.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--self-test", action="store_true")
    source.add_argument("--trace", type=Path)
    source.add_argument("--scenario", type=Path)
    args = parser.parse_args()
    if args.self_test:
        controls()
    else:
        try:
            with (args.trace or args.scenario).open(encoding="utf-8") as stream:
                print(verify(stream, scenario=args.scenario is not None),
                      "paired deliveries and completions")
        except (OSError, UnicodeError):
            raise SystemExit("GB720 unreadable scene trace") from None
        except ValueError as error:
            raise SystemExit(str(error)) from None
