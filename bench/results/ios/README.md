# iOS counter measurements

Run `python3 -B bench/runtime/simulator_idle.py` without arguments to
replay the [20 pairs](phase.json) from [the hosted comparison](https://github.com/SincSol/golden-blood/actions/runs/53296881630/job/165053623245)
at b5e950f. Test the earlier failures with
`python3 -B bench/hosts/ios/test_timing.py`. The [method](../../../adapters/blood_ui/ios/)
uses Blood 0.0.30 and the same shared counter on both sides.

Measurement | Bare | Attached
---|---:|---:
Main to first foreground submission, p95 ms | 1,944.757 | 582.247
Owner creation, p95 ms | 16.883 | 19.579
Observe active scene, p95 ms | 0.153 | 0.802
Full callback, p95 µs | 44.250 | 40.209
Late intervals out of 240 | 130 | 123

The attached typed dispatch took 1.375 µs at p95. This includes the
epoch check, lease validation and increment. The outer clock also covers
the action lookup, UIKit checks, native call and Blood handle access.
Neither lane achieved consistent frame pacing. The relative gates
passed on this run. The large variation across all five comparisons
precludes a general speed claim. No sample measures physical display.

## Process idle observation

Use the [dedicated workflow](../../../.github/workflows/simulator-idle.yml)
on a hosted Mac. It builds unsigned simulator executables and creates
one temporary iPhone 16. For each lane require a complete 13-turn scene,
wait ten seconds, record process counters and sleep for 600 seconds.
Read the counters again and require the same process identity and scene
receipt. Terminate the test app before launching the other lane.

Compare endpoint RSS and unstripped development executable bytes.
Subtract CPU ticks, package wakes and interrupt wakes within each lane.
These are separate cumulative counters. Keep process activity separate
from framework attribution. The test checks identity across endpoints.
It does not assert continuous foreground activation, physical phone
battery use or eight-hour stability.
