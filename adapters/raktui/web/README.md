# Isolated RaktUI browser entry

Use the patched workspace only. [CI](../../../.github/workflows/raktui-web.yml)
stages the identical model and counter.logic from the desktop app. It
substitutes a browser entry in the application directory. The partner
toolkit stays unchanged. The entry imports raktui.page and exposes
page_open, page_turn, page_refont, page_count and page_close.

Provide one page handle with matching toolkit imports to attach. Push
toolkit input through the owner and request a wake. The adapter interprets
[turn deadlines](https://github.com/rbaljinder/RaktUI/blob/183d93c1fd254bd9915a28891b3c7313804e04cc/web/page/page.blood#L69).
It releases the page box and calls the host disposer once. The renderer
and host listeners must live in a disposable browsing context because the
[pinned host](https://github.com/rbaljinder/RaktUI/blob/183d93c1fd254bd9915a28891b3c7313804e04cc/web/js/host.js)
does not expose listener removal.

Run `node adapters/raktui/web/test.mjs` to replay deadlines and restoration.
CI builds the real module, checks its exports and matches the emitted JS
to the toolkit tree, dependency lock, logic and module. A modified host
file must fail. This is a development receipt, not a signed bundle.

Run `python3 -BS adapters/raktui/web/replay.py upstream OUTPUT` after
asset verification with Chrome and ChromeDriver on PATH. The temporary
site uses the partner packer for fonts and checks host bytes again.
A pointer click must reach count 1 before hiding and restoring a tab.
Reload must release one page, restart at zero and reject stale wakes.
Closing twice must leave no live page or font callback.

[Linux Chrome replay](https://github.com/SincSol/golden-blood/actions/runs/53195661280/job/164730947472)
uses SwiftShader. After warmup, 20 alternating pairs reached count 12
in each lane. Navigation through the first WebGL finish took 181.9 ms
bare and 179.9 ms attached at p95. Neither lane skipped a frame interval.
Isolated dispatch took 0.13 µs per call at p95 over 20 batches of 10,000.
These timings cover this browser fixture only. Physical display latency
and device GPU performance remain UNVERIFIED.
