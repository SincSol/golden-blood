# M0-13 · Reload boundaries

Run `python3 -B bench/reload/probe.py` on macOS or Linux with Python 3.10+, Clang and Blood 0.0.30 on PATH. The [Linux workflow](../../.github/workflows/reload.yml) uses the same command. The test creates temporary packages outside the repo. It requires no installed UI, credentials or live services.

The [Blood guide](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/docs/targets.md#L45) requires matching versions. The probe uses one compiler and one worker for both the development host (`--export-rt`) and its images (`--emit dylib --state-type sample.State`). The [upstream tests](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/compiler/drive/build/targets_tests.blood#L985) put native inputs on the host side.

## What ran

Local M4 Pro, macOS 26.6.2, Blood 0.0.30 build 76630ce8. A [Blood host](host.blood) enters a [POSIX harness](host.c). Only the owner invokes image code. A condition variable pauses a worker with one completion outstanding. The owner retires the generation, releases and joins that worker, and rejects the old ticket before clearing the function pointer and closing the image. Accepting even one retired result fails the test. A new ticket must produce the expected value. This exercises a controlled interleaving with one handler. The worker never runs inside the image.

Edit | Result | Recommended policy
---|---|---
Body | Four exchanges produced 9, 8, 9, 8. Counter stayed at seven after the initial increment. No stale deliveries. | Candidate only for an explicitly compatible development host.
Exported signature | State hash unchanged. GB735 refused the extra parameter before calling it. | Rebuild the matching caller and restart.
State field | State hash changed. GB733 refused the image. | Restart. Only restore data after validating its schema.
Manifest | Adding Env left the state hash unchanged. GB736 refused the edit. | Recompute permissions and restart after review.
Native C | Rebuilding the host changed its reported revision from 1 to 2 and reset the generation to 1. | Restart the host. State initializes afresh.

After three refused edits the original image still returned 8 in generation 6. The export guard compares the single known declaration in this fixture. It cannot assess arbitrary ABI changes. If the state sidecar is missing, unknown or invalid, stop. For ADR 0010 default to restart until a host proves the calling contract, native dependencies, compiler, grants, state and callback drain all match. No runtime plugin loading.

Warm wall time from completed write through build, load and acknowledged result was 439880583, 440969583, 426048083 and 425550500 ns. Each image has a distinct output path. All four fit 3 s to a headless result. No frame was presented. Frame latency, app check ≤500 ms, test ≤3 s, build ≤5 s and paired overhead ≤100 ms check and ≤10% rebuild remain UNVERIFIED here. [Bare command measurements](../edit/README.md) have a different workload.

## Visible Linux control

The [isolated example](../../examples/probes/live_reload/main.blood) uses Blood ui's own runner. The [Linux workflow](../../.github/workflows/live-reload.yml) stages the example under apps in an ephemeral Blood 0.0.30 source checkout at c28f09053cb2fdabfd3bd6ee6aa8222ad3614309. It builds the host and images in development mode using the same compiler. Run this workflow on Ubuntu 24.04 with its pinned wgpu-native dependency, Clang 19 and a private Xvfb display. It never operates on a developer's desktop.

In [one visible run](https://github.com/SincSol/golden-blood/actions/runs/53172560777/job/164657803628), a center click invoked generation 1 once and took the counter from six to seven. A worker held a generation 1 ticket while the driver changed the image body from adding one to adding two. The [worker](../../examples/probes/live_reload/exchange.c) took exclusive ownership after any active image call, invalidated the ticket and refused its completion through the same gate used by clicks. It replaced the callable before closing the old image. The owner never waits for that lock. A contended click fails the test. The original window still showed the same pixels before the next click. Generation 2 took seven to nine on the second callback. No extra receipt was observed.

The [observer](visible.py) recorded 237,348,121 ns from the completed edit through the rebuild, handoff, synthetic input and first observed stable image change. It confirms stability afterward. This single software-rendered observation fits 3 s. It is neither a reference-device p95 nor an estimate of framework overhead. The test holds one synthetic completion and exercises a controlled exchange. A free-running scheduler, overlapping clicks, app-owned image data and generalized ABI compatibility remain UNVERIFIED. The other four edit classes were tested only in the controlled POSIX fixture above.

## Per-host policy

Host | Body edit | Other four edits | Counter and stale callback evidence
---|---|---|---
macOS POSIX | Isolated reload | Restart | Seven preserved and zero stale deliveries in the local exchange sequence.
Linux POSIX | Run fixture in CI | Restart | The job requires the same sequence and fails on stale delivery or lost state.
Windows | Restart | Restart | UNVERIFIED. This fixture uses POSIX loading and synchronization.
Web | Refresh | Refresh | UNVERIFIED. [Wasm rejects this image mode](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/compiler/drive/build/targets.blood#L383).
iOS | Relaunch | Relaunch | UNVERIFIED. [Apple app targets use static output or IR](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/docs/targets.md#L44).
Android | Relaunch | Relaunch | UNVERIFIED on an Activity and device.
Blood ui | Linux body candidate only | Restart | One Linux window preserved seven, rejected a stale ticket and showed nine. macOS and Windows visible exchange UNVERIFIED.
zrowui | Restart | Restart | [SDK and wake limits](../hosts/zrowui/README.md) remain. No native swap tested.
RaktUI | Restart | Restart | UNVERIFIED. Needs its own pinned host and UI dependency.
BloodUI | Excluded | Excluded | No execution while licence clearance is pending.

For each remaining host, repeat with an open window, a pending service, a first-frame receipt and the same counter checks before enabling reload. The [classification spike](https://github.com/SincSol/golden-blood/issues/15) authorizes no production loader.
