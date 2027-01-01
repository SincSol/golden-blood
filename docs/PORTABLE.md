# Portable application guide

The examples use Blood 0.0.30. Desktop CI runs the portable executable and workspace tests. The Web job invokes the exported probe in Node. iOS and Android CI check unsigned arm64 outputs. A cross-build does not establish native lifecycle or screen behavior. Keep UI ownership with the selected adapter.

## Start and stop an app

See [the portable entry](../examples/portable/probe.blood). Launch with an owned vector of argument strings. An absent argument returns None. On the owner thread, pass each signal to `golden.advance` and notify listeners only on Changed.

Start moves Cold to Ready. Suspend moves Ready to Suspended. Resume moves Suspended to Ready. Repeating a notification at its destination returns Duplicate. Starting while suspended or suspending or resuming before startup returns Invalid. Close moves any living phase to Stopped. Subsequent Close returns Duplicate and other signals return Stopped. No native handle or callback survives in this state machine.

Run `blood test pkg/golden/lifecycle_tests.blood`. The app supplies its arguments explicitly. The package requests no process or window authority.

## Borrow a view during an owner turn

Create one [port](../adapters/contract/port.blood) per app and retain it across recreation. Keep it move-only. Attach a unique nonzero window ID with major version 1 and declare whether the adapter can synchronously lend a view. The protocol is experimental until M2. Only one attachment may be active. A token belongs to that port alone. Never route tokens between apps or use the ID as an address.

Carry a token with worker data. Validate it on the owner thread with `wake`. Resolve any native view solely inside the adapter's synchronous `with_view` callback. Retaining a token confers no native lifetime. An absent view capability returns Unsupported. Cancel before teardown. Only the first Ok from detach authorizes releasing the host listener. Reattachment increments the generation even for the same ID.

Run `blood test adapters/contract` for version rejection, cancellation, duplicate registration and stale delivery. [The portable example](../examples/portable/probe.blood) uses the same gate without a native view.

## Replay the counter offline

Run `blood test examples/counter/headless` from the root. [The demo](../examples/counter/headless/drive.blood) shows, increments, hides, resumes, increments again and quits at 15 ms of fake time. Both replays must finish at two. Invalid input includes a backwards timestamp and a click while hidden. No clock or UI service is available to this fixture.

The [logic package](../examples/counter/logic/count.blood) contains only count and increment. Import it unchanged from each presentation. Run `blood run portable.main` for a zero-exit smoke test. This trace supplies no frame or service timing evidence. Measure the 20 ms first-frame and 10 µs call limits and missed frames with attached hosts under #38.

## Startup failures

Give each launch its own `golden.diagnostics()` slot. The adapter classifies a missing host as GB101 or invalid configuration as GB102. Pass that fault to `golden.start`. Invalid leaves the app cold with its original arguments. Take the report once, fix the fault and retry with None. The slot accepts only typed causes. It holds no native message, user path or argument. The JSON output is limited to 256 bytes and contains a code, operation, cause, fix and help reference.

See [the failure and retry example](../examples/portable/probe.blood) and run `blood test pkg/golden/error_tests.blood` to decode both reports.

## Replay adapter observations

Run `blood test adapters/contract/tests` with no window. [The fixture](../adapters/contract/tests/replay.blood) prescribes a controlled trace with two attachments of the same ID. Supply observations from the actual receiver and denote each delivery by its generation. Report StaleDropped against generation one only when that completion was discarded. A successful wake must name generation two. The borrower runs once inside the owner turn. A denied request has no dispatch.

Expect Passed for the complete trace. [Negative controls](../adapters/contract/tests/replay_tests.blood) cover a duplicate owner and provider, stale delivery, extra back action, unauthorized dispatch, incomplete coverage and a late event. The six-target probe exercises the portable verifier. Event order alone cannot validate inset measurements, rendering, native callback registration or real platform support. Keep those receipts separate.

## Choose one service provider

Create a [registry](../adapters/contract/providers/select.blood) once per app. Supply the full set of offers when registering a tray, dialog or notification service. Only Selected permits installing a handler. Two offers, including identical ones, return Duplicate before registration. A second registration cannot replace the original. No matching backend yields Unsupported.

The service dispatcher requires an authorization callback on every request. Wire the trusted broker at composition time. The [portable example](../examples/portable/probe.blood) denies its tray request. Run `blood test adapters/contract/providers` to see allowed and revoked calls for both provider types. These tests exercise dispatch semantics and grant no OS authority. Native service timing and frame attribution remain unmeasured.

## Validate a recipe

See [the typed fixture](../adapters/contract/manifest/recipe_tests.blood) for a Linux declaration. Use schema and contract major 1, numeric three-part versions, immutable lowercase 40-hex library revision and unique compiler pins. Supply one recipe per declared target with one bootstrap owner, a numeric SDK floor, optional unique operations and 1–64 relative host assets. Each asset needs separate lowercase 64-hex content and ABI digests. The build host must resolve beneath its trusted root, prevent symlink escape and compute actual receipts independently. The validator compares declarations with those receipts. It never downloads or opens a file.

Run `blood test adapters/contract/manifest`. Expect rejection of a future schema, a second owner, missing files and swapped digests. Keep recipe resolution out of the app edit loop. The portable probe covers rejection across targets. Compiler speed gates are tracked separately in #51.

## Create a split desktop app

Build the CLI with `blood build --dev --frozen golden_cli.main -o golden` at the root. The development bundle reads trusted resources from the repository root. Set GOLDEN_HOME to its absolute path when invoking the binary elsewhere.

```sh
./golden new ../example --ui blood-ui --target macos --json
cd ../example
blood pkg fetch
blood build --dev --frozen counter.desktop.main -o counter
```

Use one of macos, windows or linux. Web and phone starters return GB202 in this version. A missing selection returns GB201. A pre-existing destination returns GB203 without modification. An I/O error after directory creation can leave a partial new directory. Inspect it before retrying elsewhere.

The starter copies the exact [counter logic](../examples/counter/logic/count.blood), core sources and a separate [presentation](../templates/counter/presentation/main.blood). The presentation alone declares ui, ui.app, FFI and the relayout callback. Eleven dependencies in the [lock](../templates/counter/package.lock) resolve to Blood c28f0905. A frozen macOS build passed with that source. This validates assembly only. Upstream UI compilation may still compile native sources. No shipping or mobile support is implied.

## Check changed files

In a generated app, run `golden check presentation/main.blood --json`. The CLI checks the existing presentation leaf only when it is the entire change set. Pass all changed paths relative to the app root. Example — `golden check logic/count.blood presentation/main.blood --json` broadens to the workspace because other packages consume the shared logic.

Empty inputs, deleted files, manifests, unknown paths and compiler-like options all select a full frozen check. The JSON selection names the scope. On GB211 run the command in the fix field for compiler diagnostics. No caller-supplied filename is passed through to a shell. Run `python3 -B apps/golden-cli/check/test_check.py ./golden` to compare six verdicts with the full compiler.

## Inspect desktop prerequisites

Run `golden doctor --json` or specify `--ui blood-ui --target macos`. The target must match the current desktop. GB202 rejects unavailable combinations before invoking tools. GB221 means PATH lacks Blood 0.0.30. GB222 means the SDK is missing. On macOS select a macOS 15+ SDK with xcrun. On Windows use the SDK developer prompt with WindowsSdkDir and WindowsSDKVersion set. The current Linux x64 recipe uses clang-19.

GB223 indicates missing Metal SDK, Direct3D 12 and DirectWrite, or wgpu-native files. GB224 means sha256sum could not confirm the [Linux recipe](../.github/workflows/counters.yml). The [v29.0.1.1 archive](https://github.com/gfx-rs/wgpu-native/releases/tag/v29.0.1.1) SHA-256 is `95a4d90c071005a98d03eab348beaa6b07e16eb00d1dcdb9f8348f75eb97ec5a`. Compare the installed shared object and both headers against the [three member digests](../apps/golden-cli/doctor/inspect.blood) measured from that archive. No native archive is required by this check on Apple or Windows.

Run `blood test apps/golden-cli/doctor/inspect_tests.blood`. This checks installation, without probing a display, driver, GPU or running application. On the development Mac a normal invocation returned GB000 and removing Blood from PATH returned GB221.

## Resolve a target before a build

The [starter resolver](../apps/golden-cli/targets/resolve.blood) allows the pinned Blood 0.0.30 desktop recipe without plugins. New can create this source on any desktop. Doctor and build additionally require the selected desktop and available SDK. No plugin recipe is qualified. Foreign SDK selection returns GB206. Missing combinations return GB202 with the same alternative for new, doctor and build.

For the generated counter, use `golden build --dev --json` after fetching the locked graph. This preview requires the exact generated configuration and fixed entry. It does not parse custom TOML, package a release or qualify an adapter. Run `python3 -B apps/golden-cli/targets/test_resolver.py ./golden` for all twelve refusals without a compiler. Repeat against the complete build command in M8-01.

## Run the generated entry

With golden on PATH and GOLDEN_HOME set to the trusted bundle, use these three commands from a development directory on Linux.

```sh
golden new example --ui blood-ui --target linux
(cd example && blood pkg fetch)
(cd example && golden run --json)
```

The [entry](../apps/golden-cli/run/entry.blood) checks the host, generated config and compiler before running the locked program in offline development mode. No custom command can be supplied. Omit --json for child diagnostics. GB231 preserves the normal child failure status. GB232 reports an interrupted run. Local macOS compilation passed but the display service failed to open and returned status 2. That checks failure propagation only. [Linux CI](../.github/workflows/counter-app.yml) requires a nonuniform visible window and a clean owner-driven close.

## Linux counter after idle

Use the desktop recipe above with a Linux target. Check `golden doctor --json` before launching. GB223 points to missing wgpu-native files. See [Linux input checks](../adapters/blood_ui/linux/) for the isolated display test.

## Bounded background work

See [worker admission](../pkg/golden/work/) and the portable cancellation example. A Busy result means admission failed. Wait for a terminal drain before retrying.

## Edit budget checks

Run [the paired gate](../bench/loop/#m2-paired-lifecycle-gate) in a new directory. Inspect all six traces even on failure.

## Runtime budget checks

Run the [runtime regression controls](../bench/runtime/) before submitting a trace. Missing evidence blocks certification.

## Browser counter

The [ui.web adapter](../adapters/blood_ui/web/) binds the Blood surface to page lifetime. Dispose it before replacing the page.

## zrowui browser turn

Use the [browser attachment](../adapters/zrowui/web/) with a page-scoped renderer and instance release callback.

## Retire borrowed scene access before iOS restoration

See the [owner replay](../adapters/blood_ui/ios/). A passing transition trace covers the adapter logic only.

## Keep Back with the active NativeActivity generation

See the [owner replay](../adapters/blood_ui/android/). A passing transition trace covers the adapter logic only.

## Reject stale ZhScene events after replacement

See the [owner replay](../adapters/zrowui/ios/). A passing transition trace covers the adapter logic only.

## Discard keyboard and back events from a retired HostActivity

See the [owner replay](../adapters/zrowui/android/). A passing transition trace covers the adapter logic only.
