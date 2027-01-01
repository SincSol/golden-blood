# Reload observations and rebuild repeat

Same M4 Pro, macOS 26.6.2, Blood 0.0.30 build 76630ce8, one worker,
fresh isolated stores. The [first run](../) missed the small build tax.
No framework change or limit adjustment preceded this repeat.
Use the [paired method](../../../../loop/) with 30 pairs per file.

Command | Bare p95 in ms | Attached p95 in ms | Applicable limit | Result
---|---:|---:|---|---
[Small build](small-build.jsonl) | 141.064 | 148.064 | 5 s and 10% | Pass, +8.836% paired
[Growth build](growth-build.jsonl) | 266.258 | 271.697 | 5 s and 10% | Pass, +5.115% paired
[Small reload](small-reload.jsonl) | 708.961 | 800.987 | 3 s | Pass, headless
[Growth reload](growth-reload.jsonl) | 653.055 | 642.660 | 3 s | Pass, headless

Recompute each row independently at the repository root with
`python3 -B bench/loop/report.py bench/results/macos-arm64/lifecycle/repeat/small-build.jsonl`,
substituting the other filenames. For a descriptive pooled comparison only,
append the repeat build rows to their matching original with 30 added to each
repeat pair ID. The resulting 60-pair p95 increases were 8.836% small and
5.048% growth. Do not overwrite the individual failures. The change between
runs does not identify a cause. Investigate variance before certifying #38.

Reload here includes image rebuild, ABI checks and a validated host response.
It excludes a screen refresh. The POSIX receiver is a test fixture.
Windows, browsers and phones require a different receiver or restart.
