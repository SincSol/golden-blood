# M1 counter measurements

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

## Missing evidence

The local Mac lacked a usable Metal device. The four recorded Mac runs failed
different limits. iOS and Android have unsigned build results only. Live scenes and Activity rotation remain
UNVERIFIED. Collect ten-minute CPU and wake attribution, eight-hour growth,
and size comparisons per target before closing #38. Keep mobile signing
outside this benchmark.
