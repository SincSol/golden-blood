# M0-01 · Bare Blood performance baseline

Blood 0.0.30 was measured without a Golden runtime or adapter.<br>
Manifest edits exceeded the check target on the 50-package workspace.<br>
The shared manifest also exceeded the test target despite cached verdicts.<br>
Reload ends at a verified headless response. Visible frames remain UNVERIFIED.<br>
Framework overhead needs matched attached runs in M1.

## Reproduce

Use the [original check, test and development build instructions](../../bench/edit/README.md) and the same one-worker pin. For the three additional runs, start from [the benchmark sources](https://github.com/SincSol/golden-blood/commit/fdf4e0ea0e9c9b0559f03e8d6e6b02069366168e) on macOS arm64. Use Python 3.10+, Apple Clang 21 and the same Blood binary for all images and hosts. The following commands create new files and refuse to overwrite earlier runs. Run them serially on AC power.

```sh
python3 -B bench/edit/test_fixture.py
python3 -B bench/edit/producer.py /tmp/native.csv
python3 -B bench/reload/body.py /tmp/body.csv
python3 -B bench/edit/restart.py /tmp/restart.csv
```

Run `python3 -B bench/edit/verify_results.py` to validate the checked-in traces and print median and p95 in milliseconds. Reject incomplete groups, skipped tests, wrong exits, stale counters and out-of-order revisions. Run the [CI controls](../../.github/workflows/edit-evidence.yml) on a small fixture to catch functional regressions. A two-sample control cannot establish a budget.

MacBook Pro M4 Pro, 24 GB, macOS 26.6.2, SDK 26.5, AC power. Blood 0.0.30 build 76630ce8, SHA-256 `f2e9986967b3ada0822e812c0e2bb3642258170ad10f06b35ed996df7ad625c8`. No competing local builds were started during the series. Thermal state and background system work were uncontrolled. This is a provisional host. No Rust, Tauri or Flutter comparison follows from these measurements.

Both graphs have a direct leaf, a shared dependency with one or 46 clients, one spare and a counter. The larger fixture has 50 packages and 100,000 nonblank Blood lines excluding manifests and C. Most functions are unreachable. Run one fresh-store control, three unchanged primes, 30 unchanged controls and 30 alternating edits per case. B precedes A. Report the 15th and 29th sorted observations without trimming. Monotonic times include command startup. Source writes, fixture creation and separate profiler runs are outside the interval. Paired AB/BA framework comparisons have a separate order from these repeated revisions.

## Native archive producer

[Raw native input measurements](../../bench/results/macos-arm64/edit/native.csv) cover 1,024 calls. Each command, graph and path gets a new workspace and store. The counter owns the FFI declaration and C file. Only its return constant changes. One case sends the result into the leaf, the other into the shared dependency through every client. Both edit the same C site. This is a producer experiment, never a required consumer build step. [Consumer archive validation](../../bench/archives/README.md) is separate.

Warm edited p95 in milliseconds | Check | Test | Dev build | Rebuild and restart
---|---:|---:|---:|---:
5 packages, leaf | 8.28 | 611.47 | 135.68 | 614.08
5 packages, shared | 8.22 | 1064.57 | 130.25 | 274.74
50 packages, leaf | 17.42 | 465.00 | 173.60 | 329.48
50 packages, shared | 17.74 | 832.08 | 172.04 | 630.99

All 256 test invocations executed one test. None reused a verdict. The slowest edited test took 3,320.40 ms and the slowest unchanged test took 3,459.92 ms. Both outliers remain in the data. Each build output was executed to verify revision A or B. Exit 0 represents A and 1 represents B. The build column stops before that execution. Restart includes it. Differences between independent series do not measure launch time.

## Body reload

[Raw image exchanges](../../bench/results/macos-arm64/edit/body.csv) use [the development host](../../bench/reload/README.md) and the same graphs. The counter entry and test lines become a state declaration and an exported operation. Only these body edits can use the fixed export and manifest snapshots. The host starts before timing. Cold means the first image build in that host's store. Each observation builds to a unique output, loads the image and waits for the correct computed value and generation. The counter stayed seven through 94 acknowledgements per scale.

Warm p95 in milliseconds | Unchanged image | Leaf body | Shared body
---|---:|---:|---:
5 packages | 535.90 | 586.89 | 624.67
50 packages | 582.84 | 637.64 | 673.69

## Process restart

[Raw process results](../../bench/results/macos-arm64/edit/restart.csv) time the development build and a fresh process through exit. The counter reports the computed total as an exit category. Body edits must return the expected changed value. Defaulted argument, defaulted field and dependency edits intentionally preserve the value. A matching exit on those three cannot establish which units were rebuilt. The native case is above.

Warm p95 in milliseconds | Body | Signature | Type | Manifest
---|---:|---:|---:|---:
5 packages, leaf | 644.83 | 665.59 | 671.73 | 830.56
5 packages, shared | 659.78 | 604.75 | 626.64 | 812.24
50 packages, leaf | 726.96 | 804.33 | 780.34 | 1897.50
50 packages, shared | 678.31 | 705.11 | 667.34 | 1913.99

All 548 exits matched their expected category. Unchanged p95 was 22.52 ms for five packages and 34.58 ms for 50. These process measurements fit 3 s at p95. The earlier [check and test series](../../bench/edit/README.md) still miss 500 ms for both growth manifest checks and 3 s for shared manifest tests.

## Decision and coverage

Keep the 500 ms check, 3 s test, 3 s reload and 5 s development build targets. A missed budget needs investigation. For [ADR 0010](https://github.com/SincSol/golden-blood/blob/planning/v1/docs/adr/0010.md), keep the main edit path on checks and window-free tests. Isolate manifest changes and native producer work. Use a fresh process by default. No release settings were required. Added check ≤100 ms and rebuild ≤10% remain UNVERIFIED without paired applications.

Target | Evidence and gap
---|---
macOS | Full headless series on one arm64 Mac. Visible frames and app overhead remain UNVERIFIED.
Linux | Ubuntu CI runs the small controls. A full reference distribution remains UNVERIFIED.
Windows | Desktop CI tests fixture construction. Execution and loader timings remain UNVERIFIED.
Web | No browser acknowledgement timer. Run process and browser timings separately.
iOS | No simulator or device receipt. Relaunch and observe the first frame on a reference phone.
Android | No Activity receipt. Relaunch and collect a device frame trace.

## Open questions

How much of the manifest cost comes from invalidation and receipt writes? How do unique edits compare with these repeated revisions? [Live adapter reload](https://github.com/SincSol/golden-blood/issues/15) and [UI-only costs](https://github.com/SincSol/golden-blood/issues/3) need independent measurements.
