"""Serial benchmark primitives. No setup, edits or receipt reads inside the timer."""
import hashlib
import json
import re
import subprocess
import time

from report import HOSTS, LIMIT_NS, require


def receipt(path):
    if path is None or not path.exists():
        return None
    stat = path.stat()
    return {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "size": stat.st_size, "mtime_ns": stat.st_mtime_ns}


def timing(command, argv, *, cwd, env, output=None, expect_unchanged=False):
    require(command in LIMIT_NS, "GB742 Unknown command")
    require(not any(str(s).startswith("--self-profile") for s in argv),
            "GB746 Profiling belongs in a separate run")
    require(command != "build" or output is not None, "GB752 Missing build output path")
    before = receipt(output)
    start = time.perf_counter_ns()
    try:
        result = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, timeout=180)
    except subprocess.TimeoutExpired:
        return dict(command=command, phase="warm", profile=False,
                    elapsed_ns=time.perf_counter_ns() - start, exit=None,
                    before=before, after=receipt(output), flags=["timed-out"])
    elapsed = time.perf_counter_ns() - start
    after = receipt(output)
    flags = []
    row = dict(command=command, phase="warm", profile=False, elapsed_ns=elapsed,
               exit=result.returncode, before=before, after=after, flags=flags)
    if result.returncode:
        flags.append("command-failed")
    if output is not None and after is None:
        flags.append("missing-output")
    if expect_unchanged and before != after:
        flags.append("unexpected-output-rewrite")
    if command == "test":
        text = (result.stdout + result.stderr).decode(errors="replace")
        for key, count in re.findall(r"\b(executed|passed|skipped|refused|cached)=(\d+)", text):
            row[key] = int(count)
        row.setdefault("cached", 0)
        if row.get("skipped") or row.get("refused"):
            flags.append("skipped-or-refused")
        if row["cached"]:
            flags.append("cached-verdict")
        if row.get("passed") != 1 or row.get("executed") != 1:
            flags.append("no-single-execution")
    return row


def profile(argv, *, cwd, env, expect_link):
    result = subprocess.run([*argv, "--self-profile-json"], cwd=cwd, env=env,
                            text=True, capture_output=True, check=True, timeout=180)
    payload, = [json.loads(line) for line in result.stderr.splitlines() if line.startswith('{"profile":')]
    stages = {stage["stage"]: stage["exclusive_ns"] for stage in payload["stages"]}
    query = payload.get("query") or {}
    return dict(phase="profile", profile=True, stages_ns=stages,
                rebuilds=query.get("rebuilds"), rechecked=query.get("rechecked"),
                flags=["unexpected-link-stage"] if not expect_link and stages.get("link", 0) else [])


def collect(stream, target, compiler, workload, revisions, prepare):
    """prepare(lane, revision) sets up a warm command outside timing and returns timing kwargs."""
    require(target in HOSTS, "GB743 No desktop timer for target")
    require(revisions and len(revisions) % 2 == 0, "GB741 Expected complete AB/BA pairs")
    for pair, revision in enumerate(revisions):
        order = ("bare", "attached") if pair % 2 == 0 else ("attached", "bare")
        for lane in order:
            row = timing(**prepare(lane, revision))
            row.update(target=target, compiler=compiler, workload=workload, pair=pair,
                       lane=lane, revision=revision)
            stream.write(json.dumps(row, sort_keys=True) + "\n")
            stream.flush()
