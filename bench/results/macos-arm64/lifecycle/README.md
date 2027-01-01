# First headless lifecycle comparison

**One limit failed.** Small development rebuilds added 12.715% at paired p95
against a 10% ceiling. Two of 30 pairs exceeded the limit, one in each
execution order. The [prior identical-workspace control](../../../loop/#measured-control)
had 4.349% spread. Repeat on a quiet machine with fresh control lanes
and inspect link stages separately. No cause is established by these rows.

Apple M4 Pro, macOS 26.6.2, Blood 0.0.30 build 76630ce8, one compiler
worker. Run [gate.py](../../../loop/gate.py) as described in the
[method](../../../loop/#m2-paired-lifecycle-gate). Each file has 30 AB/BA
pairs. Each lane receives the same body edit. Times below are milliseconds.
Compute paired p95 from per-pair differences or ratios before rounding.
Subtracting or dividing the two p95 columns would give a different result.

Trace | Bare p95 | Attached p95 | Paired p95 change | Gate
---|---:|---:|---:|---
[Small check](small-check.jsonl) | 11.771 | 11.557 | +1.089 ms | Pass
[Small test](small-test.jsonl) | 493.829 | 502.893 | +23.463 ms | Pass
[Small build](small-build.jsonl) | 143.293 | 147.943 | +12.715% | Fail
[Growth check](growth-check.jsonl) | 88.962 | 87.921 | +0.967 ms | Pass
[Growth test](growth-test.jsonl) | 2430.384 | 2414.623 | +46.504 ms | Pass
[Growth build](growth-build.jsonl) | 266.433 | 273.272 | +5.048% | Pass

The development executable grew by 448 bytes for small and 464 for growth
in every pair. These are unstripped outputs. The attached lane imports
the lifecycle and opens and closes an app in main. Neither lane draws.
The headless test exercises the shared fixture count, without the main entry.

Replay at repository root with
`python3 -B bench/loop/report.py bench/results/macos-arm64/lifecycle/small-build.jsonl`.
Expect exit 1. The other five files return 0.

UNVERIFIED for #38 are paired host startup, first frame, worker burst recovery,
CPU and wake attribution, eight-hour RSS, stripped binary size, reload, and
the other five targets. Keep those rows open. Do not substitute build times
for process or screen timing.

See [the independent rebuild repeat and headless reload](repeat/).
The original budget miss remains recorded above.
