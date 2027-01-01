# AppKit menu attachment

[The counter](../../../examples/counter/macos/main.blood) uses the existing
[Blood app delegate and menu](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/mac/shell_mac.m#L2813).
Only attach after opening the first runner window. Add one target-action
item to the existing app submenu. Post a wake with no user data. The
runner drains one pending action on the owner thread. Reject duplicate
installation, delegate replacement, menu replacement and stale dispatch.
Remove just the owned item before runner shutdown. The marker 60004 is
private to this test app.

Use Blood 0.0.30 with a clean source checkout at the commit above. Run
`python3 -B adapters/blood_ui/macos/probe.py "$BLOOD_SOURCE"` to compile
the two benchmark variants, syntax-check AppKit, verify behavior without
menu authority and build the counter. The checkout stays unchanged.

On a graphical Mac with Metal, append `--live`. This opens temporary
counter windows. Require the same window to become hidden and then
visible twice. Reject duplicate counter windows, missing menu ownership
or a second increment. After the counter quits cleanly, run the
[paired presentation check](../../../bench/runtime/README.md#native-frame-comparison).
Both stages must pass. A non-graphical host cannot supply this receipt.

The Objective-C syntax check, Blood check, one focused test and development
link passed on macOS 26.6.2 arm64. Live execution returned 11 before
opening a window with IOSurfaceSharedEventAddEventListener failure
10000003. [Two hosted runs](../../../bench/results/presentation/#startup-and-dispatch)
passed the menu and visibility checks. The first failed startup timing.
The second missed two extra frame deadlines.
On a display host confirm two hide and show cycles, a single increment
and quit. Codes 12–14 indicate menu attachment or identity failure.
15–18 indicate action, delivery or shutdown failure. 19–20 mean initial
visibility or native hide failed. This integration
fixture is separate from the normal developer edit loop.

After the timed scene, the live probe starts one extra bare and one
extra attached process with [Metal tracing](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/mac/metal_mac.m#L722).
Compare permit_us, drawable_us and encode_commit_us for the second
two-frame group with the other groups. Both initial jobs showed a stall
on the fourth presentation. Tracing adds work. Neither diagnostic launch
contributes to the 20 pairs or changes their verdict.
