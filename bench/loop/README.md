# M0-18 · Paired edit measurements

Use [capture.py](capture.py) for measurement and [report.py](report.py) for a single matched workload. The [A/A pilot](pilot.py) validates the instruments with two identical bare workspaces. Its second lane is named attached to exercise the report format. It contains no Golden runtime and cannot establish overhead.

## Repeat the controls

Use Python 3.10+ and pinned Blood 0.0.30 at the repository root.

```sh
python3 -B bench/loop/test_report.py
python3 -B bench/loop/report.py bench/loop/control.jsonl
python3 -B bench/loop/pilot.py /tmp/loop-control
python3 -B bench/loop/report.py /tmp/loop-control/check.jsonl
```

Use a fresh output path. The pilot primes each lane three times and alternates 30 leaf edits on each of two disposable five-package workspaces per command. Each lane gets its own warm cache and one compiler worker. Raw JSON Lines files hold the clock samples. A separate file per command holds the profile replay on an unchanged revision.

The [fixed trace](control.jsonl) uses synthetic durations. Bare and attached p95 are 300 and 310 ms. The p95 of the paired increases is **80 ms**. The other pair adds 10 ms. Subtracting independent percentiles would hide the 80 ms increase. For a negative control, replace the first duration with zero in a temporary copy. Expect GB749 and exit 2.

```sh
python3 -c 'from pathlib import Path; print(Path("bench/loop/control.jsonl").read_text().replace("200000000", "0", 1), end="")' > /tmp/loop-zero.jsonl
python3 -B bench/loop/report.py /tmp/loop-zero.jsonl
```

## Measurement boundary

Pass `collect` an output stream, target, compiler digest, workload ID, ordered revisions and a preparation callback. Supply one trace per machine, scale, adapter, edit and command. Use the same workload ID only when inputs and toolchains match apart from the framework. The callback prepares the specified lane and revision and returns the arguments for `timing`. Never alter a user's checkout. Start with clean disposable copies, pin native dependencies and retain the same stores through the sequence.

- The timer covers process start through exit on a monotonic nanosecond clock. It excludes preparation, receipt hashing and profiling. For reload the command must wait for the correct frame receipt. A build alone cannot supply this metric.
- A build records SHA-256, byte length and modification time before and after. Set `expect_unchanged` on a no-change control. A rewritten executable raises a flag. Rewriting can also mean copying from cache. Confirm an unexpected link stage in the separate profile replay before attributing cost. No compiler stage attribution is inferred from the stopwatch.
- Preserve executed, cached, skipped, refused and passed counts. One executed test is required for the execution distribution. A reused verdict remains useful as cache evidence. Keep it out of the execution report. Never drop a failed pair to get a passing run.
- Even pairs run bare then attached. Odd pairs reverse order. Validate pair number, revision, command, compiler and workload before comparing. Use 30 pairs for reference runs and two for CI controls. The reporter accepts smaller balanced traces for tests only. It does not certify a reference machine.
- Sort each distribution and take one-based rank ceil(0.95 × count). Measure per-pair deltas and percentage changes before ranking. The percentage uses exact fractional arithmetic before display. Any zero duration is inconclusive.

Exit 0 means a valid trace is within the configured thresholds. Exit 1 means a budget miss. Exit 2 means invalid or incomplete evidence. GB746 rejects profiled samples, GB747 rejects flagged observations and GB750 rejects a missing execution. Keep the absolute targets of 500 ms check, 3 s test, 3 s acknowledged reload and 5 s dev build. Allow at most 100 ms added check and 10% added rebuild. The [bare distribution](../../docs/research/PERFORMANCE_BASELINE.md) still has manifest misses. A/A noise or the fixed fixture cannot settle the M1 comparison.

## Coverage

The [desktop workflow](../../.github/workflows/desktop.yml) checks the trace, negative controls and a two-pair pilot on macOS, Linux and Windows. Web, iOS and Android return GB743 from this desktop process timer. Their build commands can be measured on a desktop host, but device and browser frame timing needs a target-specific receiver. All six policy branches are exercised in tests.

## Measured control

On an M4 Pro with macOS 26.6.2, Blood 0.0.30 build 76630ce8 and one worker, 30 pairs per command produced these observations. See [raw rows and the six profile controls](../results/macos-arm64/paired).

Command | First lane p95 | Second lane p95 | Paired p95 increase
---|---:|---:|---:
Check | 11.089 ms | 10.904 ms | 0.644 ms
Development build | 115.725 ms | 117.339 ms | 4.349%
Test | Inconclusive | Inconclusive | 2 executions, 58 cached verdicts

The unchanged build controls preserved both output receipts. No profile control flagged an unexpected link. The test trace returns GB747 and exit 2 because cached verdicts were present. The build spread consumes a meaningful part of the 10% allowance even for identical workspaces. Repeat matched controls on a quiet reference host before diagnosing a regression. Keep the threshold unchanged.

## M2 paired lifecycle gate

Run `python3 -B bench/loop/gate.py /tmp/new-trace-directory` on a quiet
host or dispatch Desktop workspace. The measured job has its own runner.
PR checks always exercise the absolute ceilings, 110 ms extra check time and
11% extra build time as negative controls. The manual job measures real costs.
Its log includes raw rows on failure. Exit 1 means a budget miss and exit 2
indicates inconclusive observations. Investigate both before promotion.

Each command uses two fresh stores with one worker and three warmups.
Compare 30 AB/BA pairs on five packages, then 50 packages and 100,000
lines. The attached lane adds one real lifecycle package and wraps main
in startup and shutdown. Each revision changes a leaf constant in both
lanes to force a new test verdict. Only the counter test runs. Building
the development entry includes the lifecycle calls. Setup and editing
stay outside the clock. Never compare traces from different hosts.

The JSON reports both p95 times, paired increases and ceilings. See
[report.py](report.py) for exact rational comparison before rounding.
The process timer rejects unsupported targets with GB743. A browser,
phone or reload result needs a separate receiver. The three-second reload
gate accepts only a complete matched reload trace. This harness does not
synthesize reloads, claim UI measurements or certify support.

## Acknowledged headless reload

On macOS or Linux run
`python3 -B bench/loop/reload_gate.py /tmp/new-reload-directory`.
The [isolated POSIX job](../../.github/workflows/reload.yml) runs two
pairs as a PR smoke test. Use 30 pairs on a quiet machine for reporting.
Each lane has its own store and persistent test receiver. The attached
image wraps its counter operation with the actual lifecycle. The bare
image performs that operation directly. Only the leaf body changes
between invocations. Both image exports have the same signature and
state layout.

Time starts after the edit and ends on the expected receiver response.
The response includes version, generation, preserved value seven and
the result of the new body. Stop on a mismatch. Apply the three-second
limit to the acknowledged headless result. A real app still requires
edit-to-visible-frame measurements with the selected host. The receiver
is for local trusted test code and has no role in plugin loading.
