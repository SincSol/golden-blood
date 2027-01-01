# M0-01 · Bare compiler edit measurements

On this machine the 50-package fixture missed the 500 ms check target for manifest edits. It met the check target for body, signature and type edits. A shared manifest edit also exceeded the 3 s test target at p95. Development builds stayed within 5 s. No Golden runtime or UI package is present. This measures the starting point only.

## Reproduce

Use Python 3.10+ and Blood 0.0.30 on PATH. From this checkout run the following commands with new output paths.

```sh
python3 -B bench/edit/test_fixture.py
python3 -B bench/edit/measure.py /tmp/blood-checks --commands check
python3 -B bench/edit/measure.py /tmp/blood-pilot --samples 2
```

Omit both optional arguments to run all three commands with 30 samples. Each command and scale gets a fresh temporary workspace and a dedicated compiler cache. Fixture creation runs once before timing. The benchmark never edits the current checkout. No setup or profiling is required for ordinary app edits.

## Primary check run

[Raw CSV](../results/macos-arm64/edit/primary/runs.csv) · [Separate stage profiles](../results/macos-arm64/edit/primary/profiles.jsonl)

MacBook Pro M4 Pro, 24 GB, arm64, macOS 26.6.2 (25G83), Apple Clang 21, SDK 26.5, AC power, one worker. Thermal warnings were unavailable. This is a development machine, pending confirmation as a reference. Blood 0.0.30 build 76630ce8, executable SHA-256 `f2e9986967b3ada0822e812c0e2bb3642258170ad10f06b35ed996df7ad625c8`. The base checkout was dd26c01 plus this benchmark. The fixture has no fetched dependencies. No competing builds were launched during the primary run.

Elapsed milliseconds for `blood check counter/count.blood`. Each pair shows median / p95. Select warm rows only, group by scale, command, node and edit, sort elapsed_ns ascending and divide ranks 15 and 29 of 30 by one million. No trimming. Times include process launch and exit. File writes, fixture preparation and instrumented samples are excluded.

Edit | 5 packages | 50 packages
---|---:|---:
Unchanged | 7.89 / 8.63 | 17.14 / 18.06
Leaf body | 8.57 / 10.88 | 18.52 / 87.45
Leaf signature | 8.50 / 10.81 | 18.52 / 86.41
Leaf type | 8.38 / 10.72 | 18.22 / 85.82
Leaf manifest | 65.76 / 79.45 | 1282.96 / 2555.97
Shared body | 8.28 / 10.66 | 18.16 / 98.58
Shared signature | 8.54 / 11.10 | 18.08 / 100.77
Shared type | 8.57 / 10.95 | 18.27 / 98.33
Shared manifest | 66.81 / 82.87 | 1297.09 / 3893.81

One uninstrumented cold control, three primes and 270 warm samples per scale precede eight profiled edits and eight restoration controls. All 580 invocations exited successfully. The largest observation was 4148.84 ms on a shared manifest edit. In the separate growth profiles both manifest edits reported 2047 rechecked versus one for a body edit. These are compiler query counters, not package counts. Investigate staging and cache writes before proposing a new budget. Keep package resolution outside normal source edits.

## Workload and limitations

[Fixture source](fixture.py) defines A and B for every edit. The root counter calls a leaf directly and one or 46 client packages that call a shared package. A spare member becomes a dependency of the edited package only during manifest B. Each source edit changes one line. B alters a constant, adds a defaulted argument or adds a defaulted field. Alternate B then A fifteen times per case. These are repeated revisions and can benefit from previously cached results. The growth workspace has 50 source files of 2,000 nonempty lines each, excluding manifests. Most declarations are unrelated to the entry point. This stresses sparse changes and does not model a large linked app.

[Two-sample pilot](../results/macos-arm64/edit/pilot/runs.csv) · [Pilot profiles](../results/macos-arm64/edit/pilot/profiles.jsonl)

The pilot exercised check, `blood test counter/count.blood` and `blood build --dev counter.main` on both scales. It captured 228 calls including cold, prime, control, edited, profiled and restore rows. The test columns separate cached verdicts from executions. All commands exited zero. A standalone host probe overlapped part of the pilot. Do not use these two-sample data for test or build gates.

## Development build distribution

[Raw build CSV](../results/macos-arm64/edit/dev/runs.csv) · [Separate build profiles](../results/macos-arm64/edit/dev/profiles.jsonl)

From commit cc24de7 on the same M4 Pro and compiler pin, with AC power and one worker, run `python3 -B bench/edit/measure.py /tmp/blood-dev --commands build` with a fresh output path. The benchmark runs `blood build --dev counter.main` with a dedicated output file. Both final programs ran successfully. No other local builds were started during collection.

Warm wall time in milliseconds, median / p95 using the same rank convention as the primary checks. The 580 invocations include 540 warm observations. All exited zero.

Edit | 5 packages | 50 packages
---|---:|---:
Unchanged | 16.96 / 17.62 | 28.78 / 29.55
Leaf body | 104.59 / 115.17 | 199.19 / 210.31
Leaf signature | 109.35 / 120.37 | 206.11 / 212.11
Leaf type | 132.26 / 141.26 | 232.47 / 240.83
Leaf manifest | 369.17 / 398.05 | 1383.02 / 1398.21
Shared body | 104.59 / 133.06 | 200.70 / 221.45
Shared signature | 109.37 / 146.48 | 223.18 / 237.32
Shared type | 123.66 / 156.39 | 227.77 / 238.92
Shared manifest | 367.15 / 375.53 | 1399.84 / 1427.49

The highest warm development build took 1,434.24 ms. All p95 values met the 5 s starting target for this synthetic workload. This is a bare compiler baseline. There is no paired framework measurement for the 10% rebuild limit.

In the separate 50-package profiles, a shared signature change reported 47 rechecked queries versus one for its body. A manifest change in either position reported 1,103. The shared manifest profile spent about 37 ms in the link stage. The overall delay warrants investigating workspace invalidation before changing link settings. These counts describe queries and do not identify every object rebuilt.

## Headless test distribution

[Raw test CSV](../results/macos-arm64/edit/test/runs.csv) · [Separate test profiles](../results/macos-arm64/edit/test/profiles.jsonl)

Use the same setup and pin as the development build run, with `python3 -B bench/edit/measure.py /tmp/blood-tests --commands test`. This was a separate run with no competing local builds. All 580 invocations reported one pass. The same 30 warm observations per case give these wall times in milliseconds, median / p95.

Edit | 5 packages | 50 packages
---|---:|---:
Unchanged | 6.81 / 7.33 | 14.71 / 15.52
Leaf body | 75.18 / 92.07 | 1961.08 / 2006.17
Leaf signature | 75.06 / 92.38 | 1957.99 / 1987.52
Leaf type | 79.81 / 92.63 | 1956.73 / 1976.03
Leaf manifest | 217.17 / 221.47 | 2966.39 / 2973.93
Shared body | 75.94 / 95.68 | 1965.84 / 1975.70
Shared signature | 75.83 / 95.57 | 1962.71 / 1983.40
Shared type | 75.43 / 94.13 | 1956.33 / 1988.73
Shared manifest | 217.08 / 220.36 | 2996.20 / 3170.25

Of 540 warm observations, 12 executed a test and 528 reused a verdict. The first B edit for each body, signature and type executed once per scale. All warm manifest edits used cached verdicts. Filter `phase=warm` by `executed=1` for the six actual runs per scale. They ranged from 541.51 to 747.77 ms on the small fixture and 2,423.48 to 2,708.07 ms on the larger fixture. These samples cannot establish a fresh-execution p95.

The shared manifest p95 of 3,170.25 ms on the growth fixture exceeded the 3,000 ms target despite verdict reuse. Keep the budget. Inspect package invalidation and separate changed manifests from ordinary source edits in the paired benchmark.

## Follow-up measurements

The [combined baseline](../../docs/research/PERFORMANCE_BASELINE.md) adds C input edits in a separate producer fixture, headless body reloads and process restarts. [Archive reuse](../archives/README.md) is an independent consumer experiment. Only the producer changes native source.

## Remaining evidence

- Measure unique edits alongside the cached A/B verdicts and compare worker limits.
- Record object receipts and linker invocations alongside query totals. The current profiles cannot identify every rebuilt unit.
- Measure a presented frame and service callback delivery in actual UI hosts under [#15](https://github.com/SincSol/golden-blood/issues/15). Keep app overhead separate from these headless results.
