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

## Simulator scene probe

For a separate, unsigned simulator bundle, pass
`--simulator /new/path/GBProbe.app` to the counter command. The bundle
uses a UIKit scene delegate instead of the link fixture and the same
Blood view and state. The linker disables ad hoc signing. Check for one
entry point, 13 owner symbols, no partner delegates and no code signature.

On a disposable Mac with an installed iOS 26 runtime, run
`python3 -B bench/hosts/ios/activate.py /new/path/GBProbe.app`.
This creates a new iPhone 16 simulator. It checks the first action,
opens Settings to background the counter and brings back the same
process. The retained action must be refused before a new action
advances the preserved count to two. Only the created simulator is
removed. No signing keys, developer accounts or physical phones are used.
These checks do not measure first display, missed frames or dispatch time.

## Paired foreground submissions

The [unsigned lifecycle run](https://github.com/SincSol/golden-blood/actions/runs/53281678575/job/165005640223)
on iPhone 16 Simulator, iOS 26.5, restored a count of one in the same
process. The old action was refused and the next action reached two.

The separate [timing job](../../../bench/hosts/ios/timing.py) installs two
unsigned apps on one fresh simulator. Both use the same controller,
shared counter, surface, callbacks and counter input sequence. The
[baseline](../../../bench/hosts/ios/bare.blood) keeps its own counter and
epoch. Its manifest omits all Golden Blood dependencies. The attached
lane uses the normal scene binding. The timed entry requests the next
display tick until the counter reaches twelve. Only the test build
links that entry. Save the JSON records from the hosted job.

Discard one launch per lane and alternate the next 20 pairs. Use the
desktop limits of 20 ms added p95, 10 µs p95 dispatch and no increase in
intervals above 16,666,667 ns. Time from entry to the first foreground
tick returning from the Blood surface. Time each increment separately,
including capture and lease validation. The same monotonic clock measures
the 12 submission intervals. Exclude simulator boot, installation,
process creation and pre-main loader work. This measures callback return,
not compositor scanout or physical device latency.

The [first run](https://github.com/SincSol/golden-blood/actions/runs/53284103280/job/165020225925)
recorded [20 pairs](../../../bench/results/ios/uncached.json). First
submission p95 was 495.804 ms bare and 372.271 ms attached. Dispatch
p95 was 44.250 and 63.250 µs respectively. Late intervals increased
from 115 to 117. Both dispatch and pacing failed. The replay must
continue to reject this sample.

The next build keeps one increment action per active epoch. It still
checks the live owner, controller and scene on each use. The test holds
the old block across a pause, checks reuse before pausing and requires
a different block after restoration. Timing still includes the lookup
and call in both lanes. Cache lifetime ends on pause or disconnect.

### Separate the host callback and the typed call

The [cached run](https://github.com/SincSol/golden-blood/actions/runs/53287320319/job/165023622561)
recorded [another 20 pairs](../../../bench/results/ios/cached.json).
P95 for the whole callback was 42.792 µs bare and 47.542 µs attached.
The two historical traces labelled that entire interval `dispatch_ns`.
Both still fail replay. Neither recorded framework dispatch separately.

For each new increment, record two nested durations. The controller
measures `callback_ns` from action lookup through UIKit validation,
the native transition, Blood handle access, the typed call and return.
The [test export](../../../bench/hosts/ios/step.blood) measures
`dispatch_ns` inside that very call, after acquiring the binding and
before returning it. This follows the [Android step](../../../bench/hosts/android/frames/step.blood).
It invokes the same dispatch function as the production export and the
view. That function validates the generation, checks the active lease
and increments the shared model. A second increment, missing reading,
stale epoch or longer inner measurement fails the test.

Keep the 10 µs absolute p95 ceiling for the 240 typed calls. Also fail
if p95 for the entire callback increases by more than 10 µs versus the
bare control. The difference between callback percentiles measures
the change in the host distribution. It cannot replace the inner clock.
The extra export and Clock grant exist only in the two timed bundles.

The [first nested run](https://github.com/SincSol/golden-blood/actions/runs/53290038656/job/165032177429)
at 243bda0 failed. Across [all 20 pairs](../../../bench/results/ios/scoped.json)
the attached dispatch p95 was 1.250 µs. Callback p95 changed from 49.000 to
47.458 µs. Startup regressed from 468.395 to 1,609.035 ms and the late
count rose from 129 to 140. The two slowest attached launches took
1.609 and 5.714 seconds. Both remain in the sample. Neither clock
explains the launch delay.

For the next comparison, the view reads the current counter once per
tick after routing, then uses that snapshot throughout drawing. Record
three additional offsets from main in each lane. They mark the start
of scene connection, return from making the window visible and return
from activating the binding. Reject missing or reversed timestamps.
The first foreground tick still ends the startup measurement. No
subtraction or outlier filtering applies to this gate.

The [snapshot comparison](https://github.com/SincSol/golden-blood/actions/runs/53292358837/job/165045474314)
at ec4a626 also failed. The [20 pairs](../../../bench/results/ios/snapshot.json)
measured 260.661 ms bare and 485.541 ms attached at p95. Late intervals
rose from 104 to 105. Typed dispatch measured 1.209 µs. Callback p95
rose from 29.083 to 43.334 µs, exceeding the 10 µs increase limit.
All three misses remain independent failure controls.

The slowest attached launch spent 615.93 ms before scene connection.
The second slowest spent 200.14 ms between window visibility and the end
of activation. These intervals cannot isolate the cost of observing the
scene. Record the return from creating the owner and the entry into
activation as well. Subtract connection from owner creation and
activation entry from activation return within each launch. These
breakdowns never replace full startup time.

The comparison now leaves one second before every simulator launch,
including warmup, to separate launches from the preceding termination.
Both lanes inline their typed dispatch helper. The attached path also
inlines the lease-checked increment. Both checks still run inside the
timer. Keep every measured pair, including the slowest launches.
