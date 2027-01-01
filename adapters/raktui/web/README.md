# Isolated RaktUI browser entry

Use the patched workspace only. [CI](../../../.github/workflows/raktui-web.yml)
stages the identical model and counter.logic from the desktop app. It
substitutes a browser entry in the application directory. The partner
toolkit stays unchanged. The entry imports raktui.page and exposes
page_open, page_turn, page_count and page_close.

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
UNVERIFIED are live WebGL input, actual font assets, identical visible
counts across reload and paired frame measurements.
