# M0-11 · Android bootstrap and Activity replacement

Recommendation for ADR 0002 — retain the selected host's entry point. The build recipe must select exactly one host and keep its Activity and back handling together. Do not register a second back callback or add a plugin-specific JNI entry point.

## Evidence from source

- Blood's [NativeActivity constructor](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/android/host/native_activity.c#L2549) allocates a host and frame token per Activity. The [renderer bootstrap](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/android/host/bootstrap_android.c#L1) covers APKs without Java code. [Destroy](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/android/host/native_activity.c#L2323) retires the token. [Input dispatch](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/android/host/native_activity.c#L2075) checks the queue generation and handles Back during pre-dispatch and normal dispatch. Keep that routing intact. A new Activity needs a new surface, even if shared logic survives.
- zrowui [loads the app library](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/android/java/Host.java#L55) and [registers native methods](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/android/c/host_android.c#L356) in JNI_OnLoad. The Java [ensure guard](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/android/java/Host.java#L80) prevents a second app start when a window arrives after a notification. [j_start](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/android/c/host_android.c#L222) starts the app. This is separate from creating the Activity.
- [HostActivity](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/android/java/HostActivity.java#L32) installs the current window. Its [back handler](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/android/java/HostActivity.java#L82) selects legacy, invoked or predictive callbacks. [j_back](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/android/c/host_android.c#L267) delivers a phase. Only a commit can count as a completed action. [onDestroy](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/android/java/HostActivity.java#L159) checks identity before clearing the current window. That check alone cannot prove that a posted callback belongs to the current Activity.

## Reproduce

Use clean checkouts at the revisions linked above, Blood 0.0.30 and Python 3.10+. From Golden Blood run

```sh
python3 -B bench/hosts/android/check.py "$BLOOD_SOURCE" "$ZROWUI_SOURCE"
```

The source check matches the 19 Java native declarations to the registered JNI names and descriptors. It must reject a shortened backMoves signature in memory. On Linux x64 add `--ndk "$ANDROID_NDK_HOME"` with NDK 27.3.13750724 as in [CI](../../../.github/workflows/android-host.yml). Compile each shell separately at API 28. Check default-visible global definitions of ANativeActivity_onCreate and JNI_OnLoad in each arm64 object. This does not inspect final APK exports.

On macOS 26.6.2 the descriptor check and the negative control passed. From the pinned Blood checkout run

```sh
blood test pkg/ui/android_vk_tests.blood -k 'native_activity.c host'
```

One test executed and passed locally. The [C harness](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/android_vk_tests.blood#L61) includes the native implementation with Android stubs. It checks [canceled and committed Back input](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/android_vk_tests.blood#L1351), [surface replacement](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/android_vk_tests.blood#L1825) and [reentrant destruction](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/android_vk_tests.blood#L2723). It cannot establish Java callback routing on a device.

## Unsigned package check

Run `python3 -B bench/hosts/android/unsigned.py "$BLOOD_SOURCE" "$ZROWUI_SOURCE" --sdk "$ANDROID_HOME"` on Linux x64 with the same pinned trees, NDK 27.3.13750724, JDK 17, SDK platform 36 and Build Tools 36.0.0. [The CI job](../../../.github/workflows/android-host.yml) runs it after the JNI checks. The two packages live in separate temporary directories. Neither leaves the runner.

The [link fixture](link_fixture.c) stands in for the application. Blood's NativeActivity uses the [inert renderer option](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/android/README.md#L311). The other package links the [zrowui host sources](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/package.blood#L12) and compiles the original Java classes and resources. Linking those resources alone failed locally because [the app supplies zrowui_tint](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/mobile/mobile_glance.blood#L199). The disposable app supplies a resource alias. No partner files change.

Check the compiled launcher, Java payload and the exported owner in the **packaged** shared object. Expect `android.app.NativeActivity` with only `ANativeActivity_onCreate`, then `dev.zrowui.host.HostActivity` with only `JNI_OnLoad`. The verifier must reject missing, combined and swapped entry points. On macOS the resource links, launch activity inspection and Java-to-DEX checks passed. The NDK link runs on Linux. This test cannot prove callback counts. The fixtures have no functional app logic. Never sign, install or distribute them.

## Remaining device trace

UNVERIFIED on a device for both shells. For each installed sample start a fresh process, queue an app result, recreate the Activity without killing the process, then deliver the old result. Record process, Activity generation and event sequence numbers only. Require one app bootstrap per process, one attached surface per live generation, no callback delivery to the retired Activity and no app restart on a new intent. Repeat once with the keyboard closed and once open. Cancel a predictive gesture before committing a second gesture. Count zero commits for cancellation and exactly one terminal response for the completed request. Record system fallback separately from an app commit.

Ask upstream about a generation-tagged attach and detach callback for results posted to Host.MAIN. Keep this issue open until both shells pass a runtime trace.

## Check the recreation trace

Use [trace.py](trace.py) for a single controlled two-Activity scenario. Record one file per host and keyboard state. Use synthetic numeric identifiers instead of real PIDs, URLs, addresses, device IDs or payloads. Each line has four space-delimited fields in this order — process token, action, Activity generation, event ID. Use zero only for process-wide generation and absent event IDs. Keep event IDs unique within the process and carry a request's original ID through completion.

```text
1 boot 0 0
1 attach 1 0
1 queue 1 1
1 detach 1 0
1 attach 2 0
1 drop 1 1
1 intent 2 2
1 queue 2 3
1 result 2 3
1 back 2 4
1 cancel 2 4
1 back 2 5
1 commit 2 5
1 detach 2 0
```

Use `boot` at app logic startup and `attach` at surface installation. Mark `detach` when callback ownership retires. The old request must reach the discard site after replacement. Log `drop` with its original generation. A `result` is delivery to app logic. Log `intent` once for a new intent. At each back request record `back`, then exactly one of `cancel`, `commit` or `fallback`. The last represents handing control back to the system.

Run `python3 -B bench/hosts/android/trace.py --trace FILE` on a complete trace. GB722 locates invalid transitions without echoing the row. GB723 means evidence is incomplete. The example above is synthetic. Running without a file exercises two passing outcomes and twelve negative controls. These controls cannot detect an event the observer omitted. Device traces and observation of both real hosts remain required for [#13](https://github.com/SincSol/golden-blood/issues/13).
