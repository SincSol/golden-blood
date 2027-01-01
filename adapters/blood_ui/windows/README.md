# Windows completion ordering

[Run the Windows job](../../../.github/workflows/windows-counter.yml) on the
pinned Blood checkout. It stages a disposable app with the same
counter.logic and golden.contract files. The native host owns the pump.
The first worker posts then joins, the owner steps the runner and sends one
typed action. The second worker posts and joins before the next turn.
Request quit, invalidate the lease, close, then attempt both deliveries.
The model must still equal one. A final native post must also fail.

Codes 11–13 identify attachment or open failure. 14–16 cover the first wake
and dispatch. 17–19 cover the pending completion and retirement. 20–23
indicate stale delivery or handle reuse. The forced joins are fixture
barriers only. Never wait for a worker in the production window callback.
The [test producer](../../../examples/probes/blood_ui/worker.c) creates
one temporary native worker and holds no application state.

This runs an offscreen native window. A successful trace does not establish
a visible compositor frame, OS-initiated WM_QUIT, dispatch latency or missed
frames. The existing desktop starter remains the visible presentation.

The second step runs the [onscreen comparison](../../../bench/runtime/README.md#native-frame-comparison)
on the same runner, without the headless argument. The comparison verifies
the staged logic and port are byte-identical. A failed open or submission
fails the job. Blood uses [DXGI Present](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/win/d3d12_win.c#L4344)
on its swap chain. Timings cover the native host call and exclude the
physical display. Keep the queued completion interleaving test separate
so joining its producer cannot affect the timing samples.
