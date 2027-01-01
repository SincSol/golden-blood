# M0-15 · Desktop webview trust boundary

Keep the optional bridge confined to the webview adapter.
Accept only the selected view's current packaged main document.
Revoke authority as soon as navigation starts.
Require a scoped, typed operation for every request.
Fail closed if the platform cannot identify the sender.

## Decision for ADR 0006 review

The adapter must supply a host-derived source tuple and document generation. A page cannot assert its own origin, view, generation or grant. Keep exactly one current session per view. Never share a bridge with a browser tab or arbitrary remote page. The webview host and the app's own packaged scripts remain trusted code. A compromised packaged script could exercise the narrow permissions still granted to that document.

The [offline experiment](../../bench/bridge/probe.py) uses one simulated packaged origin, HTTPS on assets.golden.invalid port 443. No network listener runs. Each real build recipe must bind one exact scheme, host and effective port to immutable local resources. No fallback to network or file URLs. Reject opaque or missing origins. The host must prove the content came from the package.

1. At navigation start invalidate the previous session, pending replies, sequence and bridge grant. Bookmark the new generation on the native navigation. Cover failed, redirected, restored and overlapping loads. If provenance is uncertain, keep the bridge disabled.
2. Accept a commit only for the expected generation and view, the main frame and packaged content at the pinned origin. A fresh grant is required. The protocol has no generic method lookup, evaluation, command string or arbitrary path.
3. Reject the wrong sender, stale session, more than 4,096 bytes or missing permission before parsing. This experimental limit is stricter than the general metadata limit. The platform may allocate a message before this check. Never queue unbounded input.
4. Require strict UTF-8 and a flat JSON object containing exactly schemaVersion, id, verb and key. Version must be integer 1. IDs are increasing positive integers up to 2,147,483,647 within one session. Duplicate keys, unknown fields, type mismatches and replays fail. The only test grant is store.read for the key counter. Every other combination fails.
5. In a real adapter intersect the app, plugin, scope and current system permission again before dispatch. For replies check the same session and grant after the work finishes. Cancel or discard on navigation, revocation or view destruction. The probe stops at a counter and performs no native work.

## Platform mapping

| Target | Candidate evidence and required experiment |
| --- | --- |
| macOS | Inspect the sending [WKScriptMessage frame](https://developer.apple.com/documentation/webkit/wkscriptmessage/frameinfo), [main-frame flag](https://developer.apple.com/documentation/webkit/wkframeinfo/ismainframe) and [security origin](https://developer.apple.com/documentation/webkit/wkframeinfo/securityorigin). Prove the chosen packaged scheme has a usable origin. Bind the listener to the navigation and remove it on detach. |
| Windows | Evaluate [WebView2 virtual host mapping](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/working-with-local-content) with no network fallback. Follow [Microsoft’s origin and navigation guidance](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/security). Test frame isolation, navigation start and document replacement before enabling a command. |
| Linux | [WebKitGTK script-message-received](https://webkitgtk.org/reference/webkit2gtk/stable/signal.UserContentManager.script-message-received.html) exposes a result without an explicit sender frame argument. [Load changes](https://webkitgtk.org/reference/webkit2gtk/stable/signal.WebView.load-changed.html) alone cannot establish the sender. Keep native messaging unsupported until a trusted per-frame route is demonstrated. |

These are documentation findings and proposed tests. Live renderer origin handling and navigation races are UNVERIFIED on all three systems. Use a packaged page, an iframe, a disallowed destination and a pending reply across reload in the later adapter spike. Do not infer support from a successful Python run.

## Replay and cost

Run `python3 -B bench/bridge/probe.py` with Python 3.10+ from the repository root. [Desktop CI](../../.github/workflows/desktop.yml) repeats it on each OS. The probe fails if any decision or fake call count differs from the expected result. The local M4 Pro run produced 22 cases with two permitted calls and 20 rejections. Selected trace rows follow.

| Input | Decision | New fake calls |
| --- | --- | ---: |
| Remote main frame | source | 0 |
| Local subframe | source | 0 |
| 4,097 bytes | size | 0 |
| Notes key outside scope | scope | 0 |
| Exactly 4,096 bytes and permitted | admit | 1 |
| Replayed ID | sequence | 0 |
| Revoked grant | permission | 0 |
| Pending navigation or stale same-origin document | session | 0 |
| Freshly authorized local document | admit | 1 |

On macOS 26.6.2 arm64, Python 3.14.7, the probe warmed 1,000 sequential requests and timed 10,000 admissions per run via perf_counter_ns. Payload construction and printing were excluded. Three nearest-rank p95 observations were 2,166, 2,167 and 2,125 ns. Median was 2,000 ns in all three. This isolates the Python guard. There is no renderer, native dispatch or reference app. The ≤10 µs framework call budget, ≤20 ms first-frame overhead and zero framework-caused missed frames remain UNVERIFIED. Measure them with the same app and host, bridge off and on, before offering this adapter.

## Open questions

Which local resource scheme preserves an unambiguous origin on macOS? Can the supported Linux webview provide sender provenance for every message? Can a real adapter suppress all outstanding replies during navigation without delaying the first frame?
