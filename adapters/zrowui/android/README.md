# Discard keyboard and back events from a retired HostActivity

Keep the [existing JNI owner](../../../bench/hosts/android/). Capture the current generation on registration and deliver it with each event. Reset keyboard visibility and pending gestures on replacement. No second JNI export. The 0.0.30 portable receiver still needs live forwarding from the 0.0.28 partner host.

Run `blood test adapters/zrowui/android` then `blood test examples/portable`. The portable probe builds into an unsigned arm64 library. It exercises the same transition logic on desktop and Wasm. No device event is inferred from an unsigned link. Native delivery, presented frames and service latency remain UNVERIFIED pending a running test host.

## Partner event mapping

Run `python3 -B bench/hosts/zrowui/mobile.py /path/to/zrowui` with Blood
0.0.28 and the clean [partner pin](https://github.com/StringNick/zrowui/tree/82a923a3f997e45214d17cb4e84adb0e420b96d8).
The [receiver](partner/main.blood) consumes SystemEvent with the source
Screen and lease. BackProgress does not start a gesture. Only BackCommit
can request exit. The desktop replay replaces the Activity using the same
ID, rejects retired events, exercises the soft keyboard and cancels one
gesture before a single exit. It also checks Android arm64 API 28 IR.
The build uses a temporary workspace and leaves the partner lock intact.

The pinned [back callback](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/android/c/host_android.c#L267-L270)
passes the phase and coordinates without an Activity generation. An
embedding host must capture the lease at registration and carry it through
the queue. Looking up the current Activity at delivery would misroute
stale input. This replay supplies that lease explicitly. Live delivery
and frame costs are still unverified.
