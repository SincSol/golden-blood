# M0-01 · Bare compiler edit measurements

On this machine the 50-package fixture missed the 500 ms check target for manifest edits. It met the target for body, signature and type edits. No Golden runtime or UI package is present. This measures the starting point only.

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

## Remaining evidence

- Run full test and build distributions with the confirmed worker limit and compare unique edits against cached A/B revisions.
- Record actual object and link receipts alongside query totals. The current profiles cannot identify every rebuilt unit.
- Native source edits await a producer CI fixture. Consumer archive replacement awaits [#18](https://github.com/SincSol/golden-blood/issues/18).
- Reload timing needs a ready-frame callback and safe reload host from [#15](https://github.com/SincSol/golden-blood/issues/15). No native or reload timing is inferred here. Other architectures remain unmeasured.
