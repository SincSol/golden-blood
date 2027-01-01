# UI hosts and attachment
Two different event loops must pass the same contract before it freezes.<br>
Use stable app IDs and translate events on the host thread.<br>
An opaque host token never proves access to a native view.<br>
Upstream builds give limited evidence. No local UI ran here.<br>
All proposed hooks need partner agreement.

## Blood ui

Read [library notes](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg/ui/README.md), [MIT](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/LICENSE), [runner](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg/ui/app/runner.blood) and [window](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg/ui/window/shell.blood). WindowHost supplies the platform. Runner manages typed window IDs and messages. Window.post_event documents a thread-safe inbox. Window.watch_fd offers an optional wake path. Runner.window_handle returns a number. Native pointer semantics are UNVERIFIED. Headless runner exists. Clipboard, alerts and haptics overlap. Keep single ownership even where the Linux [desktop service](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg/ui/desktop/desktop.blood) may return Unsupported. Blanket Linux failure and absence of tray remain UNVERIFIED.

[Setup](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg/ui/README.md#L71) calls for Clang 19+, Vulkan, wgpu-native v29 and development headers on Linux. Windows uses experimental D3D12. Browser and phones use [web](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg/ui/web/README.md), [Android](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg/ui/android/README.md) and [iOS](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg/ui/ios/surface.blood) surfaces. Medium desktop difficulty, high on phones. M0-08 must prove that an external completion can wake a sleeping loop without also borrowing a Window across threads.

## zrowui

Read [MIT](https://github.com/StringNick/zrowui/blob/c0ec72f4dec738110e9401233ff79d2d6b3ef7d5/LICENSE), [0.0.28 pin](https://github.com/StringNick/zrowui/blob/c0ec72f4dec738110e9401233ff79d2d6b3ef7d5/workspace.blood), [setup](https://github.com/StringNick/zrowui/blob/c0ec72f4dec738110e9401233ff79d2d6b3ef7d5/README.md), [window reconciliation](https://github.com/StringNick/zrowui/blob/c0ec72f4dec738110e9401233ff79d2d6b3ef7d5/pkg/zrowui_ui/window_set.blood) and [loop](https://github.com/StringNick/zrowui/blob/c0ec72f4dec738110e9401233ff79d2d6b3ef7d5/pkg/zrowui_ui/run_windows.blood). Its own Windows trait and WindowSet turn state and messages into window lifetimes. It uses its own host, including [descriptor watches](https://github.com/StringNick/zrowui/blob/c0ec72f4dec738110e9401233ff79d2d6b3ef7d5/pkg/zrowui_ui/watches.blood) and [host wake](https://github.com/StringNick/zrowui/blob/c0ec72f4dec738110e9401233ff79d2d6b3ef7d5/pkg/host/contract.blood). A window ID is enough to route messages. A portable native handle is UNVERIFIED. High difficulty because [tray](https://github.com/StringNick/zrowui/blob/c0ec72f4dec738110e9401233ff79d2d6b3ef7d5/pkg/zrowui_ui/run_windows_tray.blood), [notifications](https://github.com/StringNick/zrowui/blob/c0ec72f4dec738110e9401233ff79d2d6b3ef7d5/pkg/platform_linux/portal_notify.blood), clipboard and phone services can duplicate providers. Audit dialog and packaging overlap in M0-09 and M0-14.

The README describes six families. Linux instructions specify HarfBuzz headers, Wayland and Vulkan. The installer mentions glibc 2.38+ and x86-64-v3 or arm64. Distinguish installer limits from deployed app floors. M0-09 should propose a supported subscription before WindowSet.turn, a detachable wake lease and exclusive opt-out of auto-installed tray and notification handlers.

## RaktUI

Read [MIT](https://github.com/rbaljinder/RaktUI/blob/0e379c7b1be5bf08f46b2161941d0301fb2edb3f/LICENSE), [0.0.28 workspace](https://github.com/rbaljinder/RaktUI/blob/0e379c7b1be5bf08f46b2161941d0301fb2edb3f/workspace.blood), [run](https://github.com/rbaljinder/RaktUI/blob/0e379c7b1be5bf08f46b2161941d0301fb2edb3f/raktui/core/run.blood#L508), [patch notes](https://github.com/rbaljinder/RaktUI/blob/0e379c7b1be5bf08f46b2161941d0301fb2edb3f/pkg/PATCHES.md) and [build jobs](https://github.com/rbaljinder/RaktUI/blob/0e379c7b1be5bf08f46b2161941d0301fb2edb3f/.github/workflows/check.yml). The run function requires ui.WindowHost with generic app messages. Its vendored toolkit must stay isolated from stock ui. Verify symbol collisions, wake forwarding, handle access and the plain variant before adoption. Prefer a supported stock path. Never silently patch. Expect inherited clipboard and host overlap, UNVERIFIED. Linux and Windows prerequisites are listed in [setup](https://github.com/rbaljinder/RaktUI/blob/0e379c7b1be5bf08f46b2161941d0301fb2edb3f/README.md). Budget high integration effort until the patched and plain test paths agree. Request a public run-with-host hook, a post-event test and a published patch-to-upstream mapping. Defer phone support.

## BloodUI

Read only [native host](https://github.com/Mail-0/BloodUI/blob/abb49de135d6be92ccf26517632d251e147f651f/native_host.blood#L472) and [README](https://github.com/Mail-0/BloodUI/blob/abb49de135d6be92ccf26517632d251e147f651f/README.md). NativeApp routes to NativeWindow over ui.WindowHost. A shared wakeup_handle exists. Map results to live entities instead of assuming messages. The implementation keeps a private wake token. Clipboard and cursor overlap. The README describes a macOS/Linux compatibility path with Blood 0.0.25 and Rust for the compatibility crate. Bare native requirements remain UNVERIFIED. The [root tree](https://github.com/Mail-0/BloodUI/tree/abb49de135d6be92ccf26517632d251e147f651f) lacks a project licence file. Unicode notices do not grant a project licence. High risk. No code reuse, redistribution, build lane or adapter until licensed and reviewed. Ask for licence clarification first, then a cancellable entity subscription and a scoped handle callback. M2-15 is a decision memo only.

## What has actually built

Cells answer whether we located a relevant successful build or test. Partial means upstream evidence short of an interactive app on our pin. Unknown means UNVERIFIED, never a negative finding. Links lead to the exact workflow or, for unknowns, the source defining the probe. Runs inspected through GitHub are distinct from reading a workflow. No local measurements. M0-02 records build, launch and input separately.

Host | macOS | Windows | Linux | Web | iOS | Android
---|---|---|---|---|---|---
ui | [unknown](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg/ui/README.md) | [partial](https://github.com/anomalyco/blood/blob/cc258cc3858219b40b49e417bfa132e361efca30/.github/workflows/ui-dxil.yml) | [partial](https://github.com/anomalyco/blood/blob/39633f0aed84cc3807826cc1c31d86a4ac0e57f8/.github/workflows/ci.yml) | [partial](https://github.com/anomalyco/blood/blob/39633f0aed84cc3807826cc1c31d86a4ac0e57f8/.github/workflows/ci.yml) | [partial](https://github.com/anomalyco/blood/blob/aab03dfccccf3c99f162c350df6c224ca1214bca/.github/workflows/ui-ios.yml) | [unknown](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg/ui/android/README.md)
zrowui | [unknown][z] | [unknown][z] | [unknown][z] | [unknown][z] | [unknown][z] | [unknown][z]
RaktUI | [partial][r] | [partial][r] | [partial][r] | [partial][r] | [unknown][r] | [unknown][r]
BloodUI | [unknown][b] | [unknown][b] | [unknown][b] | [unknown][b] | [unknown][b] | [unknown][b]

[z]: https://github.com/StringNick/zrowui/blob/c0ec72f4dec738110e9401233ff79d2d6b3ef7d5/README.md
[r]: https://github.com/rbaljinder/RaktUI/blob/0e379c7b1be5bf08f46b2161941d0301fb2edb3f/.github/workflows/check.yml
[b]: https://github.com/Mail-0/BloodUI/blob/abb49de135d6be92ccf26517632d251e147f651f/README.md

Blood jobs show [Windows WARP tests](https://github.com/anomalyco/blood/actions/runs/53139619327), [Linux headless and Wasm replay](https://github.com/anomalyco/blood/actions/runs/53144292343) and [iOS seams on a Mac](https://github.com/anomalyco/blood/actions/runs/53147607104). RaktUI’s [check](https://github.com/rbaljinder/RaktUI/actions/runs/52832512248) includes macOS and Linux builds, a Windows picture and Wasm artifacts. A separate [live run failed](https://github.com/rbaljinder/RaktUI/actions/runs/52836130641). Cause UNVERIFIED. No inference from a badge.

## Single owners

One host per process entry, with listener fan-out and exactly one completion. Validate these proposals on cold start, resume and teardown in M0-08 through M0-11.

- macOS keeps the existing host delegate and menu. [Blood sets both](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg/ui/mac/shell_mac.m#L2814). Contribute identified menu actions through a host callback. No delegate replacement.
- Windows leaves dispatch and quit to the selected host. Register a wake endpoint with its loop. Never start a nested pump.
- iOS leaves app delegate and per-scene registration in the chosen shell. Route by scene generation. Android uses one Activity and one registration path per host. [Blood’s NativeActivity path](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg/ui/android/host/bootstrap_android.c) may bypass JNI_OnLoad. [zrowui exports it](https://github.com/StringNick/zrowui/blob/c0ec72f4dec738110e9401233ff79d2d6b3ef7d5/pkg/platform_android/jni.blood#L69). Register plugins via the existing callback or explicit bootstrap. Reject duplicate symbols.
- Notification callbacks go to one host-owned delegate with a deadline and exactly-once reply. Route validated links through one cold/warm queue, deduplicated by delivery ID, then to a ready scene. Fail unsupported if the host cannot cooperate.
- [Blood Native](https://github.com/erkamyaman/blood-native/blob/2050af03b33ea19f47148c8f6bcfb32e669aa15a/README.md) describes Expo and Plasma paths, including Swift and Java hosting. Study shell ownership independently of its rendering and JS stack. No implied compatibility.

## Draft contract

These operations are protocol requirements. The linked cells assess available building blocks, not proof of safe composition. M0-08 and M0-09 verify desktop composition, M0-10 and M0-11 phones, M1-08 Web. UNVERIFIED applies to every partial or unknown mapping.

Operation or event | Blood ui | zrowui
---|---|---
Attach and run | [partial · Runner.open][a] | [partial · run_windows_with](https://github.com/StringNick/zrowui/blob/c0ec72f4dec738110e9401233ff79d2d6b3ef7d5/pkg/zrowui_ui/run_windows.blood)
Create from config | [yes · Window.open][w] | [yes · desktop_win_open][d]
Find by app ID | [yes · Runner.find_slot][a] | [yes · WindowSet.index_of][s]
Show or hide | [yes · Window.set_visible][w] | [yes · desktop_win_show and desktop_win_hide][d]
Request close and dispose | [partial · Window.close][w] | [partial · WindowSet.press_close][s]
Wake | [yes · Window.post_event][w] | [yes · DesktopLoopWake.wake](https://github.com/StringNick/zrowui/blob/c0ec72f4dec738110e9401233ff79d2d6b3ef7d5/pkg/zrowui_ui/desktop_services.blood#L252)
Drain and deliver on owner | [partial · Runner.send][a] | [partial · WindowSet.tell][s]
Borrow window or view | [partial · Window.host_handle][w] | [unknown · native view][d]
Lifecycle, link, insets, IME, appearance and back | [unknown · unified callback][a] | [unknown · unified callback][s]
Stop and detach | [partial · Runner.request_quit and Runner.close][a] | [partial · WindowSet.ask_to_leave][s]
Headless driver | [yes · Runner.open_headless][a] | [unknown · isolate turn][s]
Recipe and target declaration | [unknown · adapter metadata][w] | [unknown · adapter metadata][z]

[a]: https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg/ui/app/runner.blood
[w]: https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg/ui/window/shell.blood
[d]: https://github.com/StringNick/zrowui/blob/c0ec72f4dec738110e9401233ff79d2d6b3ef7d5/pkg/zrowui_ui/desktop_host.blood
[s]: https://github.com/StringNick/zrowui/blob/c0ec72f4dec738110e9401233ff79d2d6b3ef7d5/pkg/zrowui_ui/window_set.blood

## Open questions

Will the partners accept these hooks? UNVERIFIED. No contact made. Record feedback via M0-09, M2-06 and M2-15. Can wake leases survive close races? Require a stress trace before freeze.
