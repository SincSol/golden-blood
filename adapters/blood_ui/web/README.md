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
