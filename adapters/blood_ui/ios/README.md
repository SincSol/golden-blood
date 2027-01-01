# Retire borrowed scene access before iOS restoration

Keep the counter in the app across scene replacement. Disconnect on background or scene loss before releasing the controller. Reuse the same scene ID in the replay and require a new lease for every view visit. The embedding app still owns the delegate. See the [native owner checks](../../../bench/hosts/ios/).

Run `blood test adapters/blood_ui/ios` then `blood test examples/portable`. The portable probe builds into an unsigned arm64 library. It exercises the same transition logic on desktop and Wasm. No device event is inferred from an unsigned link. Native delivery, presented frames and service latency remain UNVERIFIED pending a running test host.

## Connect an embedding scene

The [example](../../../examples/counter/ios/SceneCounter.m) listens to the
specific UIWindowScene. Keep one GBSceneCounter per logical scene on the
main thread. The embedding app still creates the BloodViewController and
sets its window. Call `observe:controller:` after the controller view joins
that scene. An unattached or duplicate observation returns NO. Keep the
same owner through backgrounding. Disconnect before discarding the view
or installing its replacement. The owner holds both UIKit objects weakly.

Capture a fresh `incrementAction` block after each foreground transition.
The old block must return NO after background, disconnect, replacement
or owner destruction. Never fetch a new block to deliver a queued result.
Read `count` on the main thread. The example retains the in-process count.
It has no on-disk recovery or rendering code.

Run `blood test --frozen examples/counter/ios/entry.blood`. The test
rejects duplicate resumes, delivery across a pause, an old generation
after reuse and disposal of an active binding. Run
`python3 -B bench/hosts/ios/counter.py "$BLOOD_SOURCE"` on macOS with
the [pinned checkout](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309).
This builds an arm64 iOS 17.4 archive and C header only in a temporary
directory. The unsigned link must contain one main, six counter exports
and the two expected classes. It uses a link-only main. Notification
delivery, visible restoration and device budgets still require a live host.
