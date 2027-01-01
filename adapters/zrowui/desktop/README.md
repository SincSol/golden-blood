# Counter through WindowSet

Run `python3 -B bench/hosts/zrowui/run.py /path/to/zrowui --counter` with
Blood 0.0.28 and the [pinned source](https://github.com/StringNick/zrowui/tree/82a923a3f997e45214d17cb4e84adb0e420b96d8).
This selects a separate disposable integration root and stages the same
counter.logic. No first-party ui package is present.

The headless driver runs WindowSet.turn, creating AppSession objects and
suppressing GPU draws. It shows and removes a second window. The first
close is vetoed. The test submits exactly two requests. A joinable Blood
thread owns the LaneWorker endpoint, answers both requests and reports
the number of wake calls. Only this isolated test waits for the producer.
No worker borrows the model, scene or lease.

The owner drains one reply under a live lease. The title becomes Count 1.
Accept close and retire the lease before draining the second reply.
Reattach the same ID, require Stale for the queued reply, reject further
sends and check for two wake signals with a final count of one. This
tests an actual producer with controlled delivery order. The wake counter
does not exercise an OS event loop.

Codes 31–34 identify open, hide and veto failures. Codes 35–40 cover
lane setup, delivery, close and wake count. Codes 41–48 identify port
binding, thread start, delivery, reuse or stale-lease failures.

On the local M4 Pro the full partner build requires SDK declarations for
NSViewCornerConfiguration that are unavailable here. The reduced link
passed the entire WindowSet trace. The initial attempt using WindowStage
failed opening or drawing a frame. This fixture does not prove native
visibility, graphics output or frame costs. Keep interactive desktop
support planned until all three real windows pass.
