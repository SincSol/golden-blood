# Counter through WindowSet

Run `python3 -B bench/hosts/zrowui/run.py /path/to/zrowui --counter` with
Blood 0.0.28 and the [pinned source](https://github.com/StringNick/zrowui/tree/82a923a3f997e45214d17cb4e84adb0e420b96d8).
This selects a separate disposable integration root and stages the same
counter.logic. No first-party ui package is present.

The headless driver runs WindowSet.turn, creating AppSession objects and
suppressing GPU draws. It shows and removes a second window. The first
close is vetoed. A LaneWorker reply causes one owner update and the title
becomes Count 1. Queue another reply, accept close, stop the lane and refuse
delivery. Require two wake signals and a final count of one. The separate
lane fixture checks a real producer. The counter trace deliberately steps
the worker endpoint synchronously to force delivery order.

Codes 31–34 identify open, hide and veto failures. 35–38 cover lane setup,
delivery and the displayed title, 39–40 teardown and wake count.

On the local M4 Pro the full partner build requires SDK declarations for
NSViewCornerConfiguration that are unavailable here. The reduced link
passed the entire WindowSet trace. The initial attempt using WindowStage
failed opening or drawing a frame. This fixture does not prove native
visibility, graphics output or frame costs. Keep interactive desktop
support planned until all three real windows pass.
