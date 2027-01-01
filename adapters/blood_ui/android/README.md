# Keep Back with the active NativeActivity generation

Use the [existing native entry](../../../bench/hosts/android/) for the Blood UI recipe. Feed created and destroyed events into the same owner on the shell thread. Accept a single committed back response after rotation and discard duplicate or retired input. No additional JNI entry point.

Run `blood test adapters/blood_ui/android` then `blood test examples/portable`. The portable probe builds into an unsigned arm64 library. It exercises the same transition logic on desktop and Wasm. No device event is inferred from an unsigned link. Native delivery, presented frames and service latency remain UNVERIFIED pending a running test host.

## Unsigned counter package

The [example](../../../examples/counter/android/main.blood) supplies the
four [AndroidApp.h exports](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/android/AndroidApp.h#L64).
It uses the pinned NativeActivity, Vulkan bootstrap and ui.android.Surface.
Only the toolkit processes input and draws. One owner handles counter
actions per surface. Closing retires its lease before dropping its
generational handle. A replacement reads nine bytes, version 1 followed
by the little-endian count. A missing snapshot starts at zero. Reject a
wrong version or length. Never persist a token or native object address.

The counter has no Escape binding. NativeActivity leaves unhandled Back
to the system. Do not request a second finish or translate a key press
into a committed gesture. The portable test covers an explicit commit
for hosts that expose it. Live Back and predictive cancellation need
device evidence.

Run `python3 -B bench/hosts/android/counter.py "$BLOOD_SOURCE"` on a
desktop with the first-party UI prerequisites. This excludes the Android
C sources and tests increment, short buffers, snapshot restoration and
a retired handle against the same Blood entry points. On the Linux
[Android runner](../../../.github/workflows/android-host.yml), append
`"$ANDROID_HOME"` to build the combined library with NDK r27d, package
the unsigned APK and check the launcher, exports and absence of a
second bootstrap. No installation or signing. The test does not time
a device frame.
