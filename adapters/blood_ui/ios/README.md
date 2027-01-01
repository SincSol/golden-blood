# Retire borrowed scene access before iOS restoration

Keep the counter in the app across scene replacement. Disconnect on background or scene loss before releasing the controller. Reuse the same scene ID in the replay and require a new lease for every view visit. The embedding app still owns the delegate. See the [native owner checks](../../../bench/hosts/ios/).

Run `blood test adapters/blood_ui/ios` then `blood test examples/portable`. The portable probe builds into an unsigned arm64 library. It exercises the same transition logic on desktop and Wasm. No device event is inferred from an unsigned link. Native delivery, presented frames and service latency remain UNVERIFIED pending a running test host.

## Connect an embedding scene

The [example](../../../examples/counter/ios/SceneCounter.m) listens to the
specific UIWindowScene. Keep one GBSceneCounter per logical scene on the
main thread. Call `makeController` on that owner and retain the returned
BloodViewController in the embedding app's window. The pinned open callback
has no context parameter, so this example accepts one live controller.
Release the previous controller before requesting another. A busy factory
returns nil. Call `observe:controller:` after the controller view joins
that scene. An unattached or duplicate observation returns NO. Keep the
same owner through backgrounding. Disconnect before discarding the view
or installing its replacement. The owner holds both UIKit objects weakly.

Capture a fresh `incrementAction` block after each foreground transition.
The old block must return NO after background, disconnect, replacement
or owner destruction. Never fetch a new block to deliver a queued result.
Read `count` on the main thread. The example retains the in-process count.
The example's [Blood surface](../../../examples/counter/ios/surface/view.blood)
routes controller events to the same counter. It cancels held input on a
new foreground epoch. Older events cannot move the epoch backwards.
There is no on-disk recovery. The UI dependency stays in a temporary
workspace used only by this example.

Run `blood test --frozen examples/counter/ios/entry.blood`. The test
rejects duplicate resumes, delivery across a pause, an old generation
after reuse and disposal of an active binding. Run
`python3 -B bench/hosts/ios/counter.py "$BLOOD_SOURCE"` on macOS with
the [pinned checkout](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309).
This builds an arm64 iOS 17.4 archive and C header only in a temporary
directory. The unsigned link must contain one main, six counter exports,
three surface exports and the two expected classes. Before linking, the
staged host test delivers a new epoch, rejects a stale event and checks
that a closed page cannot receive more input. It uses a link-only main. Notification
delivery, visible restoration and device budgets still require a live host.
