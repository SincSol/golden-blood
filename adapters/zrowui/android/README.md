# Discard keyboard and back events from a retired HostActivity

Keep the [existing JNI owner](../../../bench/hosts/android/). Capture the current generation on registration and deliver it with each event. Reset keyboard visibility and pending gestures on replacement. No second JNI export. The 0.0.30 portable receiver still needs live forwarding from the 0.0.28 partner host.

Run `blood test adapters/zrowui/android` then `blood test examples/portable`. The portable probe builds into an unsigned arm64 library. It exercises the same transition logic on desktop and Wasm. No device event is inferred from an unsigned link. Native delivery, presented frames and service latency remain UNVERIFIED pending a running test host.
