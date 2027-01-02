# Shared worker admission

Create one pool per process with the host CPU allowance. Zero disables admission.
The owner serializes admit, take, cancel, finish and receive. Hand only copied Job
values to workers. Post finishes back to the owner. Never share a mutable pool.

Use take on an available host slot and on each completion, stopping at None.
On a background dispatcher use [burst](pool.blood) to process the queued
prefix on up to four joinable threads, subtracting any occupied slots.
The owner waits for all joins. Never call it from a UI thread. Pass a
capture-free entry that maps its own chunk in place. The sender owns all
queue state and publishes completions in admission order. Cancellation
before the burst is respected. While it runs, owner commands wait for the
join. For cancellable in-flight work use the asynchronous take/finish path.

A spawn refusal returns the host IoError. Drain pending results even on
error, then retry or cancel the unstarted suffix. The [probe](../../../bench/runtime/burst/main.blood)
shows the successful path. Only native callers supplying Threads.Live require
Scheduler for it. The queue itself has no grant. On Web use take with
browser async operations. The earlier batch helper remains available to
callers supplying their own Tasks provider. Blood PoolTasks retains threads
after a burst on the tested hosts. Do not use it for idle-sensitive work.

A one-worker pool keeps one reservation inline. Its slot moves from
queued to running to terminal and becomes free only after receive.
Cancellation may move a queued job straight to terminal. The second
outstanding reservation transfers the first into the matching queue
once, including any cancellation flag. A threaded burst also moves a
queued slot into contiguous storage. Expanded pools stay expanded.

Only pop the tail for a single waiting job, a single result or the exact
last running ID. The general removal path preserves order for every other
case. Keep out-of-order completion and cancellation covered together.

Wake on the first pending terminal. Drain at most 32 or 1 ms per turn and rearm
if pending is positive. Buffered needs no additional wake. Cancelled running
work holds its slot until finish. A late or duplicate finish is Stale. Never
reuse a pool after replacing the host until outstanding jobs have been joined.
All 128 reservations include terminal space. The stress test checks vector
capacity in bytes, including empty slots. Payloads here are integers, no external
buffer or unbounded object store is included.

The [portable probe](../../../examples/portable/probe.blood) runs a cancellation
on desktop and Wasm and builds into unsigned phone libraries. Zero active slots
after join is an application invariant. Blood may retain its own system threads
and allocator pages. Physical idle wake, thread retirement and eight-hour process
memory require separate paired traces in #38. No device claim from a cross-build.

The [eight-hour Mac comparisons](../../../bench/results/presentation/#eight-hour-worker-retirement)
cover the isolated pool. On Windows, the [paired check](../../../bench/runtime/windows_workers.ps1)
fails on any new surviving thread in either process, including the control.
Two extra threads in both lanes in [one run](https://github.com/SincSol/golden-blood/actions/runs/53202284084/job/164751974719)
did not recur in the [repeat](https://github.com/SincSol/golden-blood/actions/runs/53202614045/job/164752999642).
Their origin remains unknown. Keep the zero-retained-thread check active.
