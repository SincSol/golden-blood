# Keep Back with the active NativeActivity generation

Use the [existing native entry](../../../bench/hosts/android/) for the Blood UI recipe. Feed created and destroyed events into the same owner on the shell thread. Accept a single committed back response after rotation and discard duplicate or retired input. No additional JNI entry point.

Run `blood test adapters/blood_ui/android` then `blood test examples/portable`. The portable probe builds into an unsigned arm64 library. It exercises the same transition logic on desktop and Wasm. No device event is inferred from an unsigned link. Native delivery, presented frames and service latency remain UNVERIFIED pending a running test host.
