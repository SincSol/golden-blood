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

## Remaining device trace

UNVERIFIED on a device for both shells. For each installed sample start a fresh process, queue an app result, recreate the Activity without killing the process, then deliver the old result. Record process, Activity generation and event sequence numbers only. Require one app bootstrap per process, one attached surface per live generation, no callback delivery to the retired Activity and no app restart on a new intent. Repeat once with the keyboard closed and once open. Cancel a predictive gesture before committing a second gesture. Count zero commits for cancellation and exactly one terminal response for the completed request. Record system fallback separately from an app commit.

Ask upstream about a generation-tagged attach and detach callback for results posted to Host.MAIN. Keep this issue open until both shells pass a runtime trace.
