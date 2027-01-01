# Baseline protocol
No local Blood results are available. Every measurement is UNVERIFIED.<br>
Measure the bare app before attaching Golden.<br>
Time ordinary commands separately from instrumented runs.<br>
Report each host and target separately, including losses.<br>
M0-01 is the first issue and owns the raw edit matrix.

## What we know

Local preflight ran on macOS 26.6.2 build 25G83, Darwin arm64. CPU model and RAM unavailable from sysctl. `blood --version` failed with command not found. Compiler version, flags at runtime, raw wall times, allocations, RSS, CPU, binary sizes and reload outcomes are all UNVERIFIED. No generated benchmark project or implementation in planning.

[Blood README](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/README.md) reports about 0.2 s for one edit in 3.6M lines. [DEV report](https://dev.to/arshtechpro/blood-a-programming-language-for-ai-agents-or-for-the-rest-of-us-2apm) lists leaf checks of 77.84 vs 541.2 ms and rebuilds of 9.5 vs 0.74 s for Blood vs Rust. Its mid-edit rebuild is 11.3 vs 7.4 s. These are third-party observations with few trials. [Sulat](https://news.sulat.com/2026/12/23/blood-compiler) and [ecosystem review](https://dsgnbyhl.com/en/blog/blood-programming-language-ecosystem) were inaccessible. The supplied 0.3–0.4 s small-project claim and all comparisons remain UNVERIFIED. Obtain exact workloads, versions and scripts or leave unreproduced. Do not size work from these figures.

## M0-01 edit matrix

1. Record host ID, OS build, CPU, RAM, disk, AC mode, thermal state, SDK, compiler version and hash, lock, flags, store path, BLOOD_JOBS and commit. Fix power mode, foreground, no competing builds. Save help and validate commands first. Start with one worker and repeat at the chosen reference limit.
2. Use an existing small counter and a fixed 50-member, 100,000 source-line fixture with known fan-out and one entry. Publish both revisions, graph and line-count rule. If a fixture is missing, record a blocked row until a reviewed fixture exists. No generation during timed edits.
3. For both scales change one leaf body constant, one public signature with a defaulted argument, one public type field, one package manifest dependency and one native source constant separately. Repeat at a shared node. Keep consumers valid. Alternate equivalent A/B revisions. Include no-change and clean controls. Native edits run only on archive producer CI. Time consumer digest changes separately.
4. Use independent warmed worktrees per command to avoid one command priming another. Prime three times, then collect 30 successful alternations and retain every failure. Measure monotonic process start through exit for `blood check FILE`, `blood test FILE` and `blood build --dev ENTRY` using the affected test path and app entry. For manifest/native edits use the consuming entry file. Label skipped tests and compare a forced input change. Measure save to first acknowledged new frame separately. Keep cold runs separate. Never discard thermal outliers without publishing them.
5. Repeat with [--self-profile](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/guide/perf.md), compare object receipts, linker invocations, touched package sets and cache hits to the predicted graph in architecture. Attribute time to check, codegen, native compile and link. Report unexpected invalidations, not just timing.
6. Publish raw rows in bench/results per commit with run ID, scale, changed node, edit kind, command, warm state, adapter, target, elapsed ns, rebuilt units, exit, test count, restart reason and trace link. Report nearest-rank median and p95. Pair AB/BA bare vs attached runs on identical inputs. Gate p95 and p95 of paired differences or percentage increases. Zero baseline means inconclusive, never pass.

## M0-02 host costs and M0-13 reload

For ui, zrowui, RaktUI and, only if licensed, BloodUI, measure the same one-window counter without Golden. Keep a blocked row for BloodUI. Build, launch, increment, background, restore and close on each candidate target. Save compiler log, artifact digest and interaction trace separately. Web uses a clean profile and browser process tree delta. Phones use physical devices for power and time. Simulator results are labelled. Record cold and warm build times, stripped bytes, process launch to first presented frame, private footprint and RSS after settling 60 s, CPU time and attributed wake events over 600 s, energy and network bytes. Repeat launch 30 times and idle three times. Compare before and after an eight-hour burst/idle cycle with equal settled windows. Use Instruments, ETW, perf, Perfetto or browser traces as applicable. Report measurement resolution, noise and background load. A rounded zero cannot hide an attributed wake.

[Target guide](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/targets.md) pairs `--emit dylib` with a same-version `--export-rt` host. For each licensed desktop host repeat all five edits with an in-flight service, open window and counter at seven. Require new behavior, state seven, one handler and safe unload after callbacks drain. Log first incompatible edit and restart reason. Until proved, only try body edits behind an opt-in development switch. Restart on ABI, state layout, grant, manifest, archive or host changes and on failure. Use browser refresh or device relaunch where images are unavailable. No claim of working hot reload.

## Gates

M1 pairs the above runs. M2 gates regressions on dedicated runners. M3 adds one million typed no-op calls in batches with matched direct-call controls and per-call samples. Measure dispatch and delivery CPU separately from OS time and queue latency. Compare scroll, resize and service-burst traces for new frame deadline misses. M9 enforces [all budgets](../../PRD.md#success-measures). Publish commands, raw data and matched results for Tauri and Flutter using the same assets, workloads, target architecture, compiler mode, release stripping and instrumentation. Count helper processes. Report missing equivalents and slower results without ranking unmatched runs.

## Open questions

Which real devices can anchor gates? Which cold and warm workloads can be independently reproduced? M0-01 must preserve missing evidence explicitly.
