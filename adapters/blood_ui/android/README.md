# Keep Back with the active NativeActivity generation

Use the [existing native entry](../../../bench/hosts/android/) for the Blood UI recipe. Feed created and destroyed events into the same owner on the shell thread. Accept a single committed back response after rotation and discard duplicate or retired input. No additional JNI entry point.

Run `blood test adapters/blood_ui/android` then `blood test examples/portable`. The portable probe builds into an unsigned arm64 library. It exercises the same transition logic on desktop and Wasm. No device event is inferred from an unsigned link. See the emulator observations below. Physical hardware remains unverified.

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
for hosts that expose it. The Back key was exercised on API 35. Predictive cancellation still needs a gesture test.

Run `python3 -B bench/hosts/android/counter.py "$BLOOD_SOURCE"` on a
desktop with the first-party UI prerequisites. This excludes the Android
C sources and tests increment, short buffers, snapshot restoration and
a retired handle against the same Blood entry points. On the Linux
[Android runner](../../../.github/workflows/android-host.yml), append
`"$ANDROID_HOME"` to build the combined library with NDK r27d, package
the unsigned APK and check the launcher, exports and absence of a
second bootstrap. No installation or signing. The test does not time
a device frame.

## API 35 emulator

Tested the plain counter separately from the timing apps. Pixel 6 Pro
arm64 AVD, 1440 × 3120 at 60 Hz, two virtual CPUs, 1536 MiB, host GPU
on an M4 Pro. Blood 0.0.30 development build with the pinned UI, NDK
r27d, SDK 36 and Build Tools 36.0.0. A disposable debug key was used
only on this emulator. The three test packages and key were removed.
No phone or store build was tested.

Launch the NativeActivity in portrait. Tap (720,1560), lock user
rotation to 1, tap (1560,720), then send Back. The observed screens
read 0, 1, 1 and 2. The same process survived rotation. The event log
showed the following sequence in milliseconds from first create.
Generation numbers label successive creates. Verify one resumed owner
and require destruction before replacement. Release the rotation lock.

Generation | Create | Resume | Pause | Stop | Destroy
---|---:|---:|---:|---:|---:
1 | 0 | 0 | 1756 | 1762 | 1763
2 | 1774 | 1776 | 4314 | 4879 | 4879

## Timing protocol

Run `python3 -B bench/hosts/android/pair.py BLOOD_SOURCE SDK NEW_DIRECTORY`
with the same toolchain. Both unsigned test packages use identical UI,
counter logic and NativeActivity. The bare lane uses the domain model
directly. Only the attached model imports the framework. The staged
test host schedules 12 increments and verifies each count. The test
clock surrounds increment only. Handle lookup, invalidation and native
drawing are outside the interval. The initial instrumentation timed
these together and could not isolate dispatch. A pilot also trapped on
an ambiguous zero return. The final probe distinguishes a zero clock
delta from a failed count and uses separate package IDs.

On an authorized dedicated GoldenBlood_API35 AVD at emulator-5580 with
both debug test packages preinstalled, run
`python3 -B bench/hosts/android/observe.py > local.jsonl`. This stops and
relaunches only the two timing apps. Alternate order after one warm-up
pair. Keep all 20 measured pairs. Use Android Activity Manager cold
launch TotalTime for initial display, Choreographer deltas for callback
cadence and SurfaceFlinger latency column two for actual presentation.
Each lane must present 13 frames. Count missed refreshes from adjacent
presentation gaps rounded to the nearest period, minus one, floored at
zero. Require no increase. Use nearest-rank p95 for display and calls.

[Recorded pairs](../../../bench/hosts/android/api35.jsonl) gave 132 ms
bare and 122 ms attached initial display, 209 ns bare and 1,375 ns
attached dispatch and zero missed refreshes in either lane. This is
emulator evidence for the increment path only. It does not predict
device latency or general plugin cost. Replay with
`python3 -B bench/hosts/android/results.py`. CI also rejects a missing
frame or pair and separate regressions in all three limits.
