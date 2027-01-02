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

## Isolated native candidate

The [newer macOS source](https://github.com/StringNick/zrowui/blob/7551bce07010544c372d83884d40560842f34341/pkg/platform_macos/c/window_view.inc)
guards the macOS 27 corner declarations. The candidate has its own
[Blood 0.0.29 pin](https://github.com/StringNick/zrowui/blob/7551bce07010544c372d83884d40560842f34341/workspace.blood).
Keep the earlier 0.0.28 contract lane intact. Check out the candidate at
7551bce07010544c372d83884d40560842f34341, set BLOOD_PKG_OFFICIAL_REPO
to a clean Blood v0.0.29 checkout and run
`python3 -B bench/hosts/zrowui/run.py /path/to/candidate --native`
inside a graphical session. Use Wayland with Vulkan on Linux.

The [native test](../../../bench/hosts/zrowui/native/main.blood) calls
run_windows_with and refuses the headless link fallback. Prepare a worker
result before the loop. Deliver it only after the first view callback.
Observe the updated count in a second view before retiring the lease and
requesting exit. Reject a late wake after return. A nonzero host status,
timeout or missing update fails the check. View callbacks alone cannot
certify compositor presentation or timing.

On a hosted desktop, `--timings` also runs the same 20-pair
[submission comparison](../../../bench/runtime/desktop_pair.py) as
Blood UI. The [single-window scene](../../../bench/hosts/zrowui/timing/scene.blood)
uses [WindowWatch](https://github.com/StringNick/zrowui/blob/7551bce07010544c372d83884d40560842f34341/pkg/zrowui_ui/watch.blood)
to wait for the first native submission and for one more after each of
12 increments. Time each dispatch separately. Only the attached app
imports the contract and checks the wake lease. The driver times process
launch to the first reported submission and the subsequent 12 turns.
Keep the same 20 ms startup allowance, 10 µs p95 dispatch limit and
16,666,667 ns late threshold. A submission can precede actual display.
