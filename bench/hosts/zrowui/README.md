# M0-09 · zrowui attachment

Recommendation for ADR 0003 — retain zrowui as the independent adapter test. Use [WindowSet.take](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/zrowui_ui/window_set.blood#L178) for typed worker answers. Use [WindowSet.tell](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/zrowui_ui/window_set.blood#L184) for host events. Keep the two queues distinct. Both mark the set changed.

## Reproduce

With Blood 0.0.28 on PATH, run `python3 -B bench/hosts/zrowui/run.py /path/to/zrowui` against a clean [v0.4.1 checkout](https://github.com/StringNick/zrowui/tree/82a923a3f997e45214d17cb4e84adb0e420b96d8). The [CI workflow](../../../.github/workflows/zrowui.yml) pins the compiler archive and the local first-party package source. The runner adds [two disposable members](../../../examples/probes/zrowui) to a scratch copy, verifies a frozen lock and runs each development binary with a 30-second limit. It leaves the original checkout intact.

- `zlane_probe passed` means a real task found a pending request after stop. Answering it produced one result and one wake. Checking the stopped state before answering suppressed both in the controlled sequence. Exit 21 or 22 indicates the respective control failed.
- `zloop_probe passed` means one system event reached the system handler. A real lane driven synchronously supplied one result and one counted wake. A headless WindowSet turn reconciled a fake tray provider twice, opened it once and detached it once. The inbox was empty after delivery and a stopped lane refused new work. Exit 11–12 checks system dispatch and registration, 13–15 checks delivery, 16 checks removal, 17–18 checks stop and total wakes.

## Attach and detach

[DesktopLoopWake](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/zrowui_ui/desktop_services.blood#L252) dispatches to the selected desktop platform. [HostWake](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/contract.blood#L89) wraps a shareable wake through [zh_wake](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/c/zh_core.c#L605). Use the host wake when zrowui owns that loop. Calling both could signal twice. The probes substitute a counting wake, so native wake delivery is UNVERIFIED.

[Lane.stop](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/lane/lane.blood#L596) closes request channels. [LaneWorker.answer](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/lane/lane.blood#L476) still wakes. Invalidate the receiver generation, stop accepting work, cancel or finish requests, join workers while the host is alive, then discard stale results and detach. A check before answering alone races shutdown.

Reserve one tray owner before startup. [macOS registers a tray](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/zrowui_ui/c/host_mac.m#L434). Use its [show and clear path](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/zrowui_ui/run_windows_tray.blood#L32) exclusively. The [Windows](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/zrowui_ui/c/host_win.c#L580) and [Linux](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/zrowui_ui/c/host_linux.c#L851) registration tables omit it. Require an explicit alternative provider or return unsupported. Ask upstream about a detachable result subscription before each wait and a tray ownership query. No upstream contact.

## Limits

The local M4 Pro on macOS 26.6.2 passed the worker test and both checks. The WindowSet native build hit [the existing SDK 26.5 block](../README.md). The runner reports that specific compiler diagnostic as UNVERIFIED. Consult the Windows and Linux job logs separately. The fake provider cannot establish native tray support, absence of live callback races or first-frame overhead ≤20 ms, service overhead ≤10 µs and zero additional missed frames. These remain UNVERIFIED across desktops.
