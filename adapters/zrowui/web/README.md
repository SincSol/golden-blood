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
the controlled callback test. WebGL drawing, device timing and complete
renderer release still need a real browser host.
