"""Preview with python3 tools/planning/sync.py. Use --apply only after approval."""
import argparse
import fcntl
import json
from pathlib import Path
import re
import subprocess
import time

parser = argparse.ArgumentParser(description=__doc__)
mode = parser.add_mutually_exclusive_group()
mode.add_argument("--apply", action="store_true")
mode.add_argument("--offline", action="store_true", help="List candidates without checking GitHub")
args = parser.parse_args()
data = json.loads(Path(__file__).with_name("backlog.json").read_text())
repo = "SincSol/golden-blood"
if data["repository"] != repo:
    raise SystemExit("Wrong repository")
issues = data["issues"]
marker = re.compile(r"<!-- golden-id: ([A-Z0-9-]+) -->")
ids = {i["id"] for i in issues}
labels = {x["name"] for x in data["labels"]}
milestones = {x["id"] for x in data["milestones"]}
if len(ids) != len(issues) or len(ids) != 188 or len(milestones) != 11:
    raise SystemExit("Check backlog IDs and counts")
for i in issues:
    if (marker.findall(i["body"]) != [i["id"]] or set(i["labels"]) - labels
            or set(i["blockedBy"] + i.get("children", [])) - ids
            or (i["milestone"] not in milestones and i["id"] != "LATER-01")):
        raise SystemExit("Invalid issue " + i["id"])

state = {"owned": {}, "last": 0}
if args.apply:
    root = Path(subprocess.check_output(["git", "rev-parse", "--git-common-dir"], text=True).strip())
    checkpoint = root / "golden-progress.json"
    lock = checkpoint.with_suffix(".lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    if checkpoint.exists():
        state = json.loads(checkpoint.read_text())


def save():
    tmp = checkpoint.with_suffix(".tmp")
    tmp.write_text(json.dumps(state))
    tmp.replace(checkpoint)


def gh(*command, payload=None, optional=False):
    while True:
        if payload is not None:
            if not args.apply:
                raise SystemExit("Write refused")
            time.sleep(max(0, state["last"] + 10 - time.time()))
            state["last"] = time.time()  # At most 361 attempts per rolling hour, including restarts.
            save()
        api = command[0] == "api"
        # Keep HTTP headers for rate limiting. Do not log them.
        call = ["gh", *command] + (["--include"] if api and "--slurp" not in command else [])
        result = subprocess.run(call, text=True, capture_output=True,
                                input=json.dumps(payload) if payload is not None else None)
        if result.returncode == 0:
            output = result.stdout
            if output.startswith("HTTP/"):
                output = output.partition("\n\n")[2]
            return json.loads(output or "null")
        error = result.stderr + result.stdout
        if re.search(r"rate limit|retry-after|HTTP(?:/\S+)? 429|abuse detection", error, re.I):
            # Paginated reads and some proxies omit headers. Wait a full window in that case.
            delay = re.search(r"retry-after\D{0,6}(\d+)", error, re.I)
            time.sleep(max(60, int(delay[1]) if delay else 3600))
            continue
        if optional and re.search(r"HTTP (403|404|405|410)", error):
            return None
        raise SystemExit(result.stderr or "GitHub request failed. Rerun to reconcile.")


def pages(path, optional=False):
    if args.offline:
        return []
    url = "repos/" + repo + "/" + path + ("&" if "?" in path else "?") + "per_page=100"
    response = gh("api", url, "--paginate", "--slurp", optional=optional)
    return None if response is None else [x for page in response for x in page]


def create(path, payload, optional=False):
    return gh("api", "repos/" + repo + "/" + path, "--method", "POST",
              "--input", "-", payload=payload, optional=optional)


if args.offline:
    print("Offline preview only. Every item is a candidate. Existing items are unknown.")
elif args.apply:
    info = gh("api", "repos/" + repo)
    if not info["has_issues"] or not info["permissions"]["push"]:
        raise SystemExit("Requires write access and enabled issues")

existing = {x["name"].casefold() for x in pages("labels")}
remote = pages("milestones?state=all")
numbers = {}
for m in data["milestones"]:
    match = [x for x in remote if re.match(r"^" + m["id"] + r"\b", x["title"], re.I)]
    if match:
        if len(match) != 1 or match[0]["title"] != m["title"] or match[0]["state"] != "open":
            raise SystemExit("Resolve milestone conflict before writing " + m["id"])
        numbers[m["id"]] = match[0]["number"]

found = {}
for x in pages("issues?state=all"):
    if "pull_request" in x:
        continue
    markers = marker.findall(x["body"] or "")
    for key in markers:
        if key in found:
            raise SystemExit("Duplicate ID " + key)
        found[key] = x
    if not markers and any(x["title"].startswith("[" + key + "]") for key in ids):
        raise SystemExit("Unmarked issue conflict " + x["title"])

for label in data["labels"]:
    if label["name"].casefold() not in existing:
        print("Create label", label["name"])
        if args.apply:
            create("labels", label)
for m in data["milestones"]:
    if m["id"] not in numbers:
        print("Create milestone", m["title"])
        if args.apply:
            numbers[m["id"]] = create("milestones", {"title": m["title"],
                                                    "description": m["description"]})["number"]


def check_first_three():
    for key, number in list(state["owned"].items())[:3]:
        view = gh("issue", "view", str(number), "--repo", repo, "--json", "title,body")
        spec = next(i for i in issues if i["id"] == key)
        body = view["body"].replace("\r\n", "\n")
        if (view["title"] != spec["title"] or body != spec["body"]
                or "## Acceptance criteria\n- [ ] " not in body or "](https://" not in body):
            raise SystemExit("Formatting check failed for " + key)
    print("First three issue bodies verified")


if args.apply and len(state["owned"]) >= 3:
    check_first_three()
for i in sorted(issues, key=lambda item: "children" in item):
    key = i["id"]
    if key in found:
        print("Skip", key, found[key]["number"])
        continue
    print("Create issue", i["title"])
    if not args.apply:
        continue
    if key in state["owned"]:
        raise SystemExit("Missing previously created issue " + key)
    body = i["body"]
    for child in i.get("children", []):
        body = body.replace("- [ ] " + child + " ", "- [ ] #" + str(found[child]["number"]) + " ")
    payload = {"title": i["title"], "labels": i["labels"], "body": body}
    if i["milestone"]:
        payload["milestone"] = numbers[i["milestone"]]
    found[key] = create("issues", payload)
    state["owned"][key] = found[key]["number"]
    save()
    if len(state["owned"]) == 3:
        check_first_three()

# Epics already contain numbered task lists. Never patch an issue body.
for i in issues:
    if "children" not in i:
        continue
    if not args.apply:
        print("Check sub-issue links or keep task list", i["id"])
        continue
    parent = found[i["id"]]
    if state["owned"].get(i["id"]) != parent["number"] or parent["state"] != "open":
        continue
    path = "issues/" + str(parent["number"]) + "/sub_issues"
    linked = pages(path, optional=True)
    if linked is None:
        print("Use numbered task list", i["id"])
        continue
    linked_ids = {x["id"] for x in linked}
    for child in i["children"]:
        entry = found[child]
        if (entry["id"] in linked_ids or state["owned"].get(child) != entry["number"]
                or entry["state"] != "open"):
            continue
        if create(path, {"sub_issue_id": entry["id"]}, optional=True) is None:
            print("Use numbered task list", i["id"])
            break
