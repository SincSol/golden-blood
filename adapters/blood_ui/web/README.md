# Web counter

On Ubuntu with the pinned compiler, set BLOOD_CC to clang-18 and
BLOOD_WASM_LD to wasm-ld-18. Run
`python3 -B adapters/blood_ui/web/build.py /path/to/blood /tmp/new-stage`.
Use a clean checkout at [the pinned revision](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/tools/ui-preview).
The private stage uses the original frame exports and window.js. The
[example](../../../examples/counter/web/view.blood) owns presentation
and imports the identical counter.logic package.

Pass the document window, openWindow, Wasm bytes, logical size and a
synchronous frame consumer to attach. Consume borrowed plane views
before any further input. Capture completion() when submitting work.
Hiding cancels the outstanding frame and invalidates its callbacks.
A persisted page retains the surface until restore. Other page exits
close it and remove all three listeners. Call close when unmounting.

The Wasm job drives real surface input through a deterministic page and
checks displayed counts across two loads. This does not measure a physical
browser frame, presentation latency, service cost or the browser cache policy.

The next job step serves just the compiled surface, partner JS and a
receipt page on localhost. A disposable Chrome profile loads the page
twice. Switch tabs around a count of one and reject a stale completion.
Require zero surviving registrations on refresh and three on the new page.
The output element records decoded Blood text, without measuring GPU
presentation or claiming a physical display.

## Browser timing check

After the visibility replay, Chrome navigates to [the comparison page](scene.html).
It starts empty. The first contentful paint is the first counter text.
Use the same Wasm bytes, viewport, presentation callback and profile in both
lanes. The bare page calls openWindow directly. Warm each lane once, then
alternate order across 20 pairs. Compare nearest-rank p95 navigation-to-paint
times. Fail above 20 ms added. Each scene also advances the counter twelve
times on successive animation callbacks. Count skipped intervals relative to
the bare median cadence, rounding to the nearest refresh. Fail on any net
increase. This measures browser frame opportunities, not display scanout.

[Completion timing](dispatch.mjs) isolates the actual contract path with a
synchronous test queue. Capture a lease, enqueue, drain and verify delivery.
Exclude the first two warmups. Use p95 of 20 batch means, each over 10,000
calls. Fail above 10 microseconds. This excludes OS and Wasm work and cannot
measure individual outliers inside a batch. Raw values appear in the Web
assembly log. Run `python3 -B adapters/blood_ui/web/test_compare.py`
for exact limits, failures and missing-data controls.
