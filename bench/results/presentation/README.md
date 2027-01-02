# M1 counter measurements

See [the six-platform report](../M1.md) for the combined verdict and newer phone and browser measurements.

Blood 0.0.30, development settings, no plugins. The runs use the same
counter logic in both lanes. Run `python3 -B bench/results/presentation/verify.py`
to recompute the summaries from the stored samples. The verifier requires
the original macOS and Windows failures to remain detectable. Negative differences in
a single run do not establish a speed advantage.

## Startup and dispatch

Each job warms both lanes once, then records 20 alternating pairs with
12 counter changes per launch. First frame is the difference between
nearest-rank p95 values. Limits are +20 ms, 10 µs per call and zero
additional missed intervals. See the [native](../../runtime/#native-frame-comparison)
and [browser](../../../adapters/blood_ui/web/#browser-timing-check) protocols.

Target | First bare ms | First attached ms | Change ms | Dispatch µs | Late bare / attached | Verdict
---|---:|---:|---:|---:|---:|---
[Chrome](chrome.json) | 56 | 52 | −4 | 3.010 | 0 / 0 | Pass
[Linux](linux.json) | 151.299 | 151.007 | −0.292 | 5.321 | 0 / 0 | Pass
[macOS initial](macos-initial.json) | 148.671 | 205.400 | +56.729 | 7.292 | 22 / 22 | Fail
[macOS repeat](macos-repeat.json) | 223.627 | 158.789 | −64.838 | 8.625 | 22 / 24 | Fail
[macOS trace job](macos-dispatch.json) | 164.632 | 171.077 | +6.445 | 10.750 | 20 / 24 | Fail
[macOS queue change](macos-queue.json) | 215.105 | 284.406 | +69.301 | 5.334 | 21 / 21 | Fail
[Windows initial](windows-initial.json) | 137.286 | 140.381 | +3.094 | 9.800 | 39 / 44 | Fail
[Windows repeat](windows.json) | 115.982 | 118.831 | +2.849 | 5.600 | 117 / 111 | Pass
[Windows deferred pool](windows-lazy.json) | 136.420 | 155.029 | +18.610 | 12.100 | 25 / 23 | Fail

[Chrome 158.0.8127.88](https://github.com/SincSol/golden-blood/actions/runs/53192659936/job/164721377400)
uses first contentful paint, animation intervals and p95 of 20 means over
10,000 completion deliveries. The [Ubuntu Xvfb job](https://github.com/SincSol/golden-blood/actions/runs/53192982403/job/164722403697)
and [Windows Server 2025 job](https://github.com/SincSol/golden-blood/actions/runs/53193385381/job/164723692745)
measure host acknowledgement and p95 of 240 individual dispatches through
the queue. Native late frames exceed 16,666,667 ns. These timings end at the host API.
Physical scanout is outside this test. The Windows job exceeded the limit by
five frames. Neither CPU attribution nor a specific cause follows from
these totals.

The [Windows repeat](https://github.com/SincSol/golden-blood/actions/runs/53194007928/job/164725681799)
reserved the first wave of queue slots at construction. Median cost of
the first dispatch in each launch went from 9.65 to 4.75 µs. The same
budget check passed. Both lanes missed many more deadlines than in the
first job. The runner variance prevents attributing the difference in late
frames to the storage change. Repeat on a dedicated host before claiming
stable frame pacing.

The [macOS 15 run](https://github.com/SincSol/golden-blood/actions/runs/53193879866/job/164725262212)
at [6709e78](https://github.com/SincSol/golden-blood/tree/6709e78/examples/counter/presentation)
passed the native menu, two hide and restore cycles, increment and quit.
Dispatch and missed intervals met their limits. The second slowest first
presentation in the attached lane took 205.400 ms, against 148.671 ms
bare. That exceeds the 20 ms difference limit by 36.729 ms. The timer
includes process launch and host startup. These samples cannot isolate a
cause. This job used the earlier queue storage policy.

The [macOS repeat](https://github.com/SincSol/golden-blood/actions/runs/53196918307/job/164734946351)
at [16e77fa](https://github.com/SincSol/golden-blood/tree/16e77fa/pkg/golden/work)
includes the newer worker queue reservation. The menu and visibility
checks passed again. The first-frame delta changed sign. The attached
lane exceeded the late-frame allowance by two. Keep both failures.

In all 80 measured launches across the two jobs the third update
(fourth presentation including initial content) took over 16.667 ms.
The [Metal backend](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/mac/metal_mac.m#L6946)
waits for a free slot at that point when three frames remain in flight.
This is a hypothesis. The paired timestamps alone cannot distinguish
time waiting for a slot from drawable acquisition or other host work.
Keep the fourth presentation in every comparison.

## Other budgets

The [headless loop](../macos-arm64/lifecycle/) added 1.089 ms at paired
p95 for small checks. Development rebuilds initially exceeded the 10%
limit at +12.715%. The [repeat](../macos-arm64/lifecycle/repeat/) recorded
+8.836%. Both samples remain available.

The [Linux burst](https://github.com/SincSol/golden-blood/actions/runs/53193550815/job/164724218572)
returned to one thread per process after 128 calculations. Bare and attached
settled at 2,121,728 and 2,068,480 bytes RSS. Stripped development sizes were
328,624 and 340,272 bytes. CPU ticks and context switches did not increase
during 5.000 seconds. This isolates [worker costs](../../runtime/#worker-retirement).
It cannot certify full-app idle or a release artifact.

On [Windows](https://github.com/SincSol/golden-blood/actions/runs/53194279589/job/164726530663)
both processes had four threads before and after the burst. No new thread
identity survived the join. During the 5.001 second observation, process
CPU time did not change. Final working sets were 4,149,248 bytes bare and
4,141,056 bytes attached.

## Worker baseline

On an Apple M4 Pro, macOS 26.6.2, the initial
[PoolTasks control](https://github.com/SincSol/golden-blood/tree/2e2b932/bench/runtime)
kept six threads per process at 600 seconds, up from one at launch.
The host and attached processes each showed zero additional context switches
and zero CPU counter change. This still fails the thread retirement requirement.
Compare the [joined worker revision](https://github.com/SincSol/golden-blood/tree/03e608b/bench/runtime)
separately. Each version pairs like work on the same scheduler in both lanes.

[Original counters](scheduler.jsonl) and [joined counters](joined.jsonl)
are the first three JSON lines of each 28,800 second run. Run
`python3 -B bench/runtime/workers.py --seconds 28800` at the linked
revisions. At the 600-second checkpoint both joined probes had only
their original thread. Neither gained CPU ticks, context switches or
RSS after settling. The attached probe added 65,536 settled bytes and
16,560 stripped development bytes. This revision predates the Windows
queue reservation change. The 600-second checkpoint cannot establish
eight-hour behavior or distinguish individual wake sources.

## After reserving queue storage

The [next checkpoint](reserved.jsonl) at [21bc30d](https://github.com/SincSol/golden-blood/tree/21bc30d/bench/runtime)
uses the same Mac, compiler, procedure and 128 requests. Each lane
returned to one thread. From settling to 600.004 seconds neither CPU
ticks nor context switches changed. RSS stayed at 2,998,272 bytes bare
and 3,063,808 bytes attached. The differences were +65,536 bytes RSS
and +16,560 bytes stripped development size. The eight-hour result
remains UNVERIFIED.

Desktop CI replays stored observations through the worker policy. Expect
only the original scheduler to fail thread retirement. The joined and
reserved samples must both pass, including the 5 MB RSS and 2 MB size
limits. This replay checks stored observations. The live burst step
separately exercises the current build.

## Isolating dispatch and startup

The [trace job](https://github.com/SincSol/golden-blood/actions/runs/53198865157/job/164741152239)
exceeded both dispatch and late interval limits. In separate diagnostic
launches, peak Metal permit waits in the second two-frame batch were
300.763 ms bare and 254.420 ms attached. Both lanes can stall. The traces
do not explain which timed intervals were caused by the framework.

The [single-entry queue change](https://github.com/SincSol/golden-blood/actions/runs/53200627856/job/164746718760)
passed dispatch and late intervals. First presentation still failed.
The two slowest attached launches took about 316 and 284 ms.
The [deferred variant](https://github.com/SincSol/golden-blood/actions/runs/53201444134/job/164749276868)
charged queue construction to the first timed dispatch. The first calls
on Windows took 9.3–21.8 µs and overall p95 exceeded 10 µs. The current
serial pool keeps the first outstanding request inline. It is created
before opening the window and uses no heap storage until requests overlap
or the dispatcher submits a queued job to a thread.
The startup limit, timer boundaries, sample count and late threshold
stay fixed. Separate the cost of those allocations from host variance
before drawing a conclusion about startup.

## Serial reservation stored inline

The [inline revision](https://github.com/SincSol/golden-blood/tree/cd2e31c/pkg/golden/work)
passed the three desktop presentation checks. The [Mac menu test](https://github.com/SincSol/golden-blood/actions/runs/53202250163/job/164751857692)
also completed two visibility cycles, one increment and quit. The fourth
presentation still stalled in both Mac lanes. A negative change in these
samples gives no assurance of a speed advantage on another runner.

Target and raw data | First bare ms | First attached ms | Change ms | Dispatch µs | Late bare / attached | Verdict
---|---:|---:|---:|---:|---:|---
[macOS deferred](macos-lazy.json) | 151.787 | 165.709 | +13.922 | 8.416 | 24 / 21 | Pass
[Windows before inline](windows-before-inline.json) | 92.137 | 101.625 | +9.488 | 4.800 | 118 / 134 | Fail
[macOS inline](macos-inline.json) | 164.861 | 149.671 | −15.191 | 7.750 | 22 / 21 | Pass
[Windows inline](windows-inline.json) | 102.751 | 100.757 | −1.995 | 5.000 | 119 / 107 | Pass
[Linux inline](linux-inline.json) | 150.499 | 149.072 | −1.427 | 2.334 | 0 / 0 | Pass

The [deferred Mac build](https://github.com/SincSol/golden-blood/actions/runs/53201444006/job/164749276164)
passed while its Windows counterpart failed on dispatch. The [Windows Android-branch run](https://github.com/SincSol/golden-blood/actions/runs/53202806156/job/164753585287)
with the earlier queue added 16 late frames. That branch also contained
a new counter restore helper. Keep it separate from the
[Windows inline](https://github.com/SincSol/golden-blood/actions/runs/53202250189/job/164751858054)
and [Linux inline](https://github.com/SincSol/golden-blood/actions/runs/53202250119/job/164751858013)
samples. Results from different hosts and revisions cannot isolate causality.

The [local burst checkpoint](inline.jsonl) uses the same Mac and
128-request protocol as the reserved queue. The burst exercises the
multi-worker path in this revision. Both processes returned to a single
thread and had unchanged CPU ticks, context switches and RSS for
600.013 seconds. The attached lane added 65,536 RSS bytes and 16,576
stripped development bytes. The separate [serial profile](../../runtime/#fixed-dispatch-profile)
compared bccb899 with the inline pool in dd26953. Each of six runs per
binary returned checksum 5000050000 for 100,000 operations. Instructions
changed from 102,087,040 to 62,913,760, heap allocations from three to
zero and buffer copies stayed at zero. Load was 8.02 on 12 cores. The
6.0 threshold rejected the comparison, so it remains unapproved.

## Eight-hour worker retirement

Run `python3 -B bench/results/presentation/verify.py` to replay the
[protocol](../../runtime/#worker-retirement) on the same M4 Pro. All four
records now include the final observation and exit verdict. Both lanes in
each pair held CPU ticks and context switches constant from settlement
through the ten-minute checkpoint to the end. The scheduler control still
fails even though its six threads slept. The three joinable revisions
returned to one blocked main thread. The desktop CI job rejects short runs,
extra CPU or switches, RSS growth and a changed verdict.

Queue | Threads after 8 h | Attached RSS at rest in bytes | Attached RSS at end in bytes
---|---:|---:|---:
[scheduler](scheduler.jsonl) | 6 | 3,850,240 | 2,834,432
[joined](joined.jsonl) | 1 | 3,047,424 | 2,228,224
[reserved](reserved.jsonl) | 1 | 3,063,808 | 2,244,608
[inline](inline.jsonl) | 1 | 3,047,424 | 3,031,040

These process counters cover the isolated worker burst. They cannot
establish idle wake attribution for a windowed app or another OS.

## Further observations

The [next Windows main run](https://github.com/SincSol/golden-blood/actions/runs/53204799812/job/164759895779)
at e864ced missed the pacing budget. [All 20 pairs](windows-main.json)
gave 121.220 ms bare and 120.038 ms attached p95 startup, 4.4 µs attached
dispatch, and 111 versus 129 late intervals. The 18 additional intervals
must still trip the gate. The [separate Windows burst](https://github.com/SincSol/golden-blood/actions/runs/53278950959/job/164996968266)
at 2e33168 grew from four to six threads in *both* processes. Both
recorded zero CPU ticks during 5,010 ms. Their working sets were
4,161,536 and 4,186,112 bytes. The thread origins remain unverified.
Keep that failure distinct from the window timing result.

The [Android API 35 emulator](../../../adapters/blood_ui/android/#timing-protocol)
used two packages on the same virtual device. P95 initial display changed
from 132 to 122 ms and p95 increment from 209 to 1,375 ns. Both lanes
presented 13 frames per launch with no missed refreshes. The
[unsigned CI build](https://github.com/SincSol/golden-blood/actions/runs/53278582710/job/164995819743)
checks both lanes. The local build measured 2,709,360 attached and 2,702,440 bare library bytes
before debug packaging. That 6,920 byte difference includes benchmark
instrumentation. Do not compare it to stripped desktop binaries.

The verifier also replays 30 pairs for each of the ten headless loop
traces, preserving the initial small-build miss, and checks the Android
receipt using the emulator gate. A successful replay means the verdicts
were reproduced. It cannot turn the failures into target certification.

## Visible starter on macOS

On an M4 Pro running macOS 26.6.2 with Metal, the
[window probe](../../runtime/#short-macos-window-comparison) used Blood
0.0.30 and [the generated starter at 6bac3ca](https://github.com/SincSol/golden-blood/tree/6bac3ca/templates/counter).
Both apps kept a visible window across each five-second interval.
The [four pairs](mac-window.jsonl) followed one discarded warmup per lane.

Measurement | Bare | Attached | Difference
---|---:|---:|---:
Maximum end RSS in bytes | 96,567,296 | 96,780,288 | +212,992
Development executable bytes | 8,532,001 | 8,534,129 | +2,128
Process CPU units across all intervals | 60,004 | 64,089 | +4,085
Context switches across all intervals | 53 | 48 | −5

The largest within-pair RSS increase was 360,448 bytes. Both processes
used CPU. This five-second observation cannot separate the framework
from the host and OS or replace longer idle and stripped-size tests.

## Windows timing on the same revision

Two independent hosted jobs started at 6444190 before either finished.
Both used the same 20-pair protocol. Keep both verdicts.

Run | Bare / attached startup p95 (ms) | Dispatch p95 (µs) | Late bare / attached | Verdict
---|---:|---:|---:|---
[A](https://github.com/SincSol/golden-blood/actions/runs/53290516764/job/165033661678) · [pairs](windows-current-a.json) | 149.114 / 146.492 | 5.7 | 48 / 44 | Pass
[B](https://github.com/SincSol/golden-blood/actions/runs/53290520294/job/165033672857) · [pairs](windows-current-b.json) | 132.154 / 121.531 | 4.1 | 104 / 118 | Fail

Subtracting each dispatch duration from its own frame leaves all four
late counts unchanged. This diagnostic cannot exclude indirect effects
such as scheduling or presentation delays. The gate uses full intervals.

In a [separate worker check](https://github.com/SincSol/golden-blood/actions/runs/53290441298/job/165033410436)
at 6feeb79, both processes grew from four threads to six. Both reported
zero CPU ticks over 5,006 ms. The updated [worker test](../../runtime/windows_workers.ps1)
holds a third process before the workload and checks for survivors
60 seconds after a failure. It retains the original verdict.

A separate Windows 11 ARM64 VM ran both x64 development builds with
Blood 0.0.30 and the generic CPU target. The VM used Python to sequence
the input and output pipes and PowerShell to read the three child processes.
The local script policy prevented direct execution of the unsigned
PowerShell file. No policy was changed. The script passed syntax parsing.
Reproduce the three lanes in an authorized test environment with
`pwsh -NoProfile -File bench/runtime/windows_workers.ps1 -ObserveTail`.

Lane | Before | After 8 s | After 13 s | 60 s later | CPU ticks in both intervals | RSS at 13 s (bytes)
---|---:|---:|---:|---:|---:|---:
Bare | 4 | 4 | 1 | 1 | 0 | 11,284,480
Attached | 4 | 4 | 1 | 1 | 0 | 11,288,576
Waiting | 3 | 3 | 1 | 1 | 0 | 11,112,448

These are nominal waits. The snapshots add command latency. No new
thread survived in any lane. This result cannot resolve the cause of
the Windows Server failure.

## Ten minutes in an open window

Each lane ran in a fresh, unmodified process after settling. See the
[protocol](../../runtime/#ten-minute-window-probes). These are single
bare-then-attached observations of a generated development starter.
They complement the alternating startup measurements above. RSS
differences are attached minus bare in bytes. Negative differences
are observations on different processes, not savings estimates.

The [M4 Pro sample](idle-darwin.json) used macOS 26.6.2 and the same
6bac3ca starter as the short test. CPU advanced 11,054,763 ticks bare
and 321,859 attached. Both reported zero package idle wakes. Interrupt
wakes were 325 and 212. Process-level activity cannot establish a zero
framework wake rate. The local sample collected counters while other
development work was running.

Host | RSS difference at start | RSS difference at end | Stripped size difference (bytes)
---|---:|---:|---:
[Mac](idle-darwin.json) | +589,824 | −11,010,048 | +32
[Linux](idle-linux.json) | −11,132,928 | −11,132,928 | +3,328
[Windows](idle-win32.json) | −352,256 | +1,597,440 | +3,584

The [Linux job](https://github.com/SincSol/golden-blood/actions/runs/53290441497/job/165033411099)
used 30 ms bare and 40 ms attached CPU time. The
[Windows job](https://github.com/SincSol/golden-blood/actions/runs/53290441497/job/165033410820)
used 46.875 ms and 62.5 ms. Both collected at 6feeb79, before the
shared counter line ending pin. Both Windows lanes used CRLF. The other
two hosts used LF. The [replay](window_idle.py) checks those source
digests and requires the original sample length, units, counters and
costs. All three observations stayed within the 5 MB and 2 MB limits
for added RSS and stripped size. No host recorded zero process CPU.

## Missing evidence

The worker soak covers eight hours in isolation. Longer observations
in full apps and attribution of CPU and wake events are still missing.
Windows pacing varied between jobs. The [first nested iOS comparison](https://github.com/SincSol/golden-blood/actions/runs/53290038656/job/165032177429)
passed typed dispatch at 1.250 µs but exceeded both startup and interval
limits. Android rotation has emulator evidence only. Browser, simulator
and emulator samples cannot establish physical device behavior.

## Android and browser idle samples

Both [the emulator](idle-android.json) and [Chrome](idle-chrome.json) ran
the full counter scene before settling. Each observation lasted at least
600 seconds. Run the [idle checks](../../runtime/#browser-and-android-idle-checks)
to collect new samples. The [replay](host_idle.py) recomputes the figures
below. It reports the browser excess even when the replay itself succeeds.

Scope | Bare / attached CPU (ms) | Start RSS difference (bytes) | End RSS difference (bytes)
---|---:|---:|---:
Android API 35 activity process | 10 / 0 | +602,112 | +528,384
Chrome 158.0.8127.88 process tree | 700 / 680 | +27,484,160 | +27,889,664

Android ran on the dedicated arm64 emulator with disposable debug signing.
Both lanes maintained their foreground activity. No CPU ticks accrued in
the attached process at 100 ticks per second. This does not resolve
sub-tick activity or wake attribution. The local log retained the bare row.
The attached row comes from the same run's terminal transcript.

The [Chrome job](https://github.com/SincSol/golden-blood/actions/runs/53292825021/job/165040918216)
used a separate clean profile for each lane. Both had 11 processes.
The two additional modules totalled 2,827 bytes uncompressed.
The summed RSS difference exceeded 5 MB at both endpoints. Shared pages
can appear in several processes. Measure proportional memory and report
the renderer separately before attributing this result to the adapter.
This observation cannot certify the browser budget.

The [hosted worker run](https://github.com/SincSol/golden-blood/actions/runs/53292825012/job/165040918916)
now includes [a waiting control](idle-windows-control.json). Each of the
three Windows processes had four threads before and after the burst,
zero new surviving threads and zero CPU ticks during 5,015 ms. The
attached working set exceeded the bare one by 65,536 bytes. This
independent pass leaves the earlier failure unexplained.
