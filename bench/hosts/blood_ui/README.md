# M0-08 · Attach to Blood UI

Decision for ADR 0002 review — let Blood own the window, turn, application delegate, menu and quit handling. A worker can signal the inbox. Only the owner should take the result and call [Runner.send](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/app/runner.blood#L2579). It returns false for an absent ID. A wake alone does not deliver an application message.

## Repeat the probe

Use the [workflow](../../../.github/workflows/blood-ui.yml) or a fresh disposable checkout of [Blood v0.0.30](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309) at that exact commit with the matching compiler. Copy [the fixture directory](../../../examples/probes/blood_ui) to `apps/loop_probe` in that checkout. Its workspace already includes `apps/*`. No upstream file changes. From the scratch checkout run

```sh
blood check apps/loop_probe/main.blood
blood test apps/loop_probe/main.blood -k "an unattached result"
blood build --dev loop_probe.main -o loop-probe
./loop-probe --headless-daemon
```

The focused test uses no graphics. Without the name filter the same file also selected upstream tests. The local run passed our test but exited 2 with 34 refusals for ui.app providing ui.WindowHost without an FFI declaration. No upstream manifest was changed. The executable opens a native offscreen window. Use the workflow's Linux dependencies including Clang 19 and checksum-pinned wgpu-native. The C thread is a single test producer. The numbers 60001 through 60003 are private markers consumed by this fixture in an isolated window. No event range is reserved for adapters.

## Read the result

- 18–19 indicate an invalid handle or unopened runner accepted a result, or worker startup failed. 20 means the native window did not open. Report this separately.
- 21 checks [Window.post_event and poll](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/window/shell.blood#L348). 22–25 check a pipe wake on POSIX, explicit watch cancellation and failed rearm. [Windows rejects descriptor watches](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/win/shell_win.c#L6123).
- 26–29 require one worker post via the [same host ABI](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/host/abi.blood#L594), receipt in the window and one typed update through the runner. This intentionally steps the inbox between turns. A production adapter must avoid competing with normal input dispatch.
- 30–33 launch a second worker before close. Its post may win or lose the race. Join it, then require a fresh worker using the retired handle to fail and reject delivery through the closed runner. Exit zero requires the count to remain one. This tests a possible overlap, without guaranteeing the scheduler interleaving or proving safety across window ID reuse.

## Ownership and gaps

[AppKit](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/mac/shell_mac.m#L3057) installs the delegate and builds the [main menu](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/mac/shell_mac.m#L2814). [Win32](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/win/shell_win.c#L3442) fans out WM_QUIT. Do not install a second owner. Ask upstream for a post-poll wake hook with a detachable token. Keep results in a bounded mailbox keyed by window generation, invalidate it before joining producers and close watches before releasing handles.

On the M4 Pro with macOS 26.6.2 and Blood 0.0.30, the local build passed and the native probe exited 20. [Headless macOS still requires Metal](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/mac/shell_mac.m#L3192). See the three job summaries for hosted results. Code 20 on a hosted Mac is explicitly UNVERIFIED and leaves the graphics-free controls in force. Visible windows, actual menu invocation and OS quit delivery are UNVERIFIED on all three systems.

Single warm observations for the initial probe on the same Mac with one worker were 0.287 s check and 0.488 s unchanged development build. These are below the 0.5 s and 5 s starter targets in this run. The focused test took 6.730 s then 5.013 s warm on the full upstream checkout, over the 3 s test target. Track this separately from a starter app. Reload ≤3 s, added check ≤0.1 s and rebuild ≤10% remain UNVERIFIED as app budgets. There is no Golden runtime in this probe.
