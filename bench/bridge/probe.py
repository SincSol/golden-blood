"""Offline webview policy experiment. No renderer, system service or real grants."""
from dataclasses import dataclass
import json
from time import perf_counter_ns


LOCAL = ("https", "assets.golden.invalid", 443)
LIMIT = 4096
GOOD = b'{"schemaVersion":1,"id":1,"verb":"store.read","key":"counter"}'


@dataclass(frozen=True)
class Source:
    # Model metadata delivered by the native host, independent of the payload.
    view: int
    document: int
    origin: tuple
    main_frame: bool = True


def unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate key")
        obj[key] = value
    return obj


class Trace:
    def __init__(self):
        self.calls = 0
        self.document = 0
        self.navigation_started()

    def navigation_started(self):
        self.document += 1
        self.pending = True
        self.session = None
        self.last_id = 0
        self.grant = False

    def committed(self, source, *, packaged):
        if not self.pending or source.view != 1 or not source.main_frame or source.document != self.document:
            return
        self.pending = False
        if packaged and source.origin == LOCAL:
            self.session = source

    def receive(self, source, data):
        if not source.main_frame or source.origin != LOCAL:
            return "source"
        if not self.session or source != self.session:
            return "session"
        if len(data) > LIMIT:
            return "size"
        if not self.grant:
            return "permission"
        try:
            body = json.loads(data.decode("utf-8"), object_pairs_hook=unique)
        except (ValueError, RecursionError):
            return "encoding"
        if type(body) is not dict or set(body) != {"schemaVersion", "id", "verb", "key"}:
            return "schema"
        if type(body["schemaVersion"]) is not int or body["schemaVersion"] != 1:
            return "schema"
        seq = body["id"]
        if type(seq) is not int or not self.last_id < seq <= 2**31 - 1:
            return "sequence"
        if body["verb"] != "store.read":
            return "verb"
        if body["key"] != "counter":
            return "scope"
        self.last_id = seq
        self.calls += 1  # Only a count. There is no native dispatch in this experiment.
        return "admit"


def controls():
    trace = Trace()
    local = Source(1, 1, LOCAL)
    remote = Source(1, 2, ("https", "remote.invalid", 443))
    trace.committed(local, packaged=True)

    def expect(label, source, data, reason):
        before = trace.calls
        result = trace.receive(source, data)
        delta = trace.calls - before
        if result != reason or delta != int(reason == "admit"):
            raise SystemExit(f"{label} expected {reason}, got {result} with {delta} calls")
        print(label, result, delta)

    expect("default", local, GOOD, "permission")
    trace.grant = True
    expect("remote", remote, GOOD, "source")
    expect("subframe", Source(1, 1, LOCAL, False), GOOD, "source")
    expect("same-origin-other-view", Source(2, 1, LOCAL), GOOD, "session")
    expect("oversized", local, GOOD.ljust(LIMIT + 1), "size")
    expect("bad-utf8", local, b"\xff", "encoding")
    expect("duplicate", local, GOOD.replace(b'"id":1', b'"id":1,"id":2'), "encoding")
    expect("unknown-field", local, GOOD[:-1] + b',"origin":"local"}', "schema")
    expect("invalid-id", local, GOOD.replace(b'"id":1', b'"id":true'), "sequence")
    expect("unknown-verb", local, GOOD.replace(b"store.read", b"other"), "verb")
    expect("denied-key", local, GOOD.replace(b"counter", b"notes"), "scope")
    expect("at-limit", local, GOOD.ljust(LIMIT), "admit")
    expect("replayed", local, GOOD, "sequence")
    trace.grant = False
    expect("revoked", local, GOOD.replace(b'"id":1', b'"id":2'), "permission")
    trace.navigation_started()
    expect("pending-navigation", local, GOOD, "session")
    trace.committed(remote, packaged=False)
    expect("remote-commit", remote, GOOD, "source")
    trace.navigation_started()
    trace.committed(Source(1, 3, LOCAL), packaged=False)
    expect("unpackaged", Source(1, 3, LOCAL), GOOD, "session")
    trace.navigation_started()
    fresh = Source(1, 4, LOCAL)
    trace.committed(fresh, packaged=True)
    expect("no-inherited-grant", fresh, GOOD, "permission")
    trace.grant = True
    expect("same-origin-stale", local, GOOD, "session")
    expect("fresh", fresh, GOOD, "admit")
    trace.navigation_started()
    trace.navigation_started()
    trace.committed(Source(1, 5, LOCAL), packaged=True)
    expect("superseded", Source(1, 5, LOCAL), GOOD, "session")
    trace.committed(local, packaged=True)
    expect("retired-commit", local, GOOD, "session")


def measure():
    source = Source(1, 1, LOCAL)
    trace = Trace()
    trace.committed(source, packaged=True)
    trace.grant = True
    samples = []
    for i in range(1, 11001):
        data = GOOD.replace(b'"id":1', f'"id":{i}'.encode())
        start = perf_counter_ns()
        result = trace.receive(source, data)
        elapsed = perf_counter_ns() - start
        if result != "admit":
            raise SystemExit("Expected a permitted sample")
        if i > 1000:
            samples.append(elapsed)
    samples.sort()
    print("Python guard ns, median and p95", samples[4999], samples[9499])


if __name__ == "__main__":
    print("case decision fake_dispatch_delta")
    controls()
    measure()
