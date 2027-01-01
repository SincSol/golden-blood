# Retire borrowed scene access before iOS restoration

Keep the counter in the app across scene replacement. Disconnect on background or scene loss before releasing the controller. Reuse the same scene ID in the replay and require a new lease for every view visit. The embedding app still owns the delegate. See the [native owner checks](../../../bench/hosts/ios/).

Run `blood test adapters/blood_ui/ios` then `blood test examples/portable`. The portable probe builds into an unsigned arm64 library. It exercises the same transition logic on desktop and Wasm. No device event is inferred from an unsigned link. Native delivery, presented frames and service latency remain UNVERIFIED pending a running test host.
