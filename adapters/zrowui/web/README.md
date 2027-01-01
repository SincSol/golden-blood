# zrowui browser turn

Use one fresh Wasm instance per page with the pinned
[web exports](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/app/web_demo/main.blood).
Pass the logical size, pixel ratio and dark flag to attach. The host owns
WebGL imports and must pass a release callback that drops the renderer
and the entire instance. No destructor export is assumed. Only the
[request bit](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/wasm_runtime/runner.blood#L521)
schedules another frame. Keep a completion lease per outstanding result.

Run `node adapters/zrowui/web/test.mjs` for the deterministic trace.
Pass the compiled demo module path to additionally check the actual
exports. The [workflow](../../../.github/workflows/partner-web.yml)
builds that module with Blood 0.0.28. This verifies ABI names alongside
the controlled callback test. The following replay adds real browser lifecycle coverage.

## WebGL handoff

The [CI replay](replay.py) opens the pinned demo twice in an isolated
Chrome profile. The [test sink](capture.mjs) consumes the partner's
[Wasm calls](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/wasm_runtime/browser_ffi.blood)
and uploads the original [instance and batch data](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/render_raster/batch_cull_tests.blood#L6)
to bounded WebGL2 buffers. It requires nonempty frames and actual tab
visibility changes. On restore the previous lease must fail. Resize must
produce another frame. Closing twice must release the instance and delete
every buffer once. Unknown imports and custom shader requests stop the test.

The sink uses [test metrics and empty glyphs](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/text_engine/wasm_backend.blood#L190).
It inspects transfers only. It cannot present the partner's shaders,
measure first visible content or establish frame pacing. Those checks
require a compatible renderer. Keep the rendering claim UNVERIFIED.

Reserve the page before initialization. Duplicate attachment must leave
the live module alone. Failed startup cancels the scheduled frame and
detaches the three listeners. Release the export reference and callback
even when a retired port remains reachable.
