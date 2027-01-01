"""Check a single scene's recreation trace. Self-tests are synthetic, never device evidence."""
import argparse
from pathlib import Path


def verify(lines):
    current = 0
    attached = False
    delivered = set()
    completed = set()
    background = set()
    for number, line in enumerate(lines, 1):
        action, generation, event = line.split()
        gen = int(generation)
        key = gen, event
        if action == "attach":
            valid = not attached and gen == current + 1 and event == "-"
            current, attached = gen, True
        elif action == "complete":
            # The delegate may owe the OS a completion after a view was retired.
            valid = key in delivered and key not in completed
            completed.add(key)
        elif not attached or gen != current:
            valid = False
        elif action == "deliver":
            valid = event != "-" and key not in delivered
            delivered.add(key)
        elif action == "background":
            valid = event == "-" and any(g == gen for g, _ in delivered - completed)
            background.add(gen)
        elif action == "detach":
            valid = event == "-"
            attached = False
        else:
            valid = False
        if not valid:
            raise ValueError(f"GB720 invalid scene transition on line {number}")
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
    print("Synthetic trace passed. Six negative controls rejected.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--self-test", action="store_true")
    source.add_argument("--trace", type=Path)
    args = parser.parse_args()
    if args.self_test:
        controls()
    else:
        try:
            print(verify(args.trace.read_text().splitlines()), "paired deliveries and completions")
        except ValueError as error:
            raise SystemExit(str(error)) from None
