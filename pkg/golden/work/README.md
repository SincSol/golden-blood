# Shared worker admission

Create one pool per process with the host CPU allowance. Zero disables admission.
The owner serializes admit, take, cancel, finish and receive. Hand only copied Job
values to workers. Post finishes back to the owner. Never share a mutable pool.

Use take on an available host slot and on each completion, stopping at None.
On a background dispatcher batch can instead run up to four fixed-value
computations through an injected Blood Tasks provider. It joins before returning.
Do not call batch from a UI thread. On Web use take with a browser async operation.
Only the native test grants Scheduler. See [tests](pool_tests.blood).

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
