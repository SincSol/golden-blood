# Reject stale ZhScene events after replacement

Route safe areas and monotonic notification IDs only through the live scene. Clear previous insets before attaching the replacement. Keep OS completion with the delegate. The [reconnection gap](../../../bench/hosts/ios/) prevents claiming actual shell forwarding. This is the Blood 0.0.30 portable side. The partner host uses 0.0.28.

Run `blood test adapters/zrowui/ios` then `blood test examples/portable`. The portable probe builds into an unsigned arm64 library. It exercises the same transition logic on desktop and Wasm. No device event is inferred from an unsigned link. Native delivery, presented frames and service latency remain UNVERIFIED pending a running test host.

## Replay partner input

Run `python3 -B bench/hosts/zrowui/mobile.py /path/to/zrowui --target ios` on macOS with Xcode and Blood
0.0.28 and the clean [partner pin](https://github.com/StringNick/zrowui/tree/82a923a3f997e45214d17cb4e84adb0e420b96d8).
The [event mapping](partner/main.blood) consumes real SystemEvent and
Screen types on desktop. The probe checks arm64 iOS 17.4 intermediate
code separately. Neither step executes the partner's UIKit delegate.

Capture the lease when registering for the scene. Pass the Screen snapshot
from that event. The router uses whole points, so round each valid edge
outward and reject negative, overflowing or overlapping spans. A notice
receives a monotonic serial from the owner. Retries reuse that serial.
Leave notice text, actions and system completion with the host.

The replay reuses a scene ID. It drops the old result and notice, refuses
duplicate delivery, then accepts one current result. Live reconnection,
serial assignment and presentation costs still need a running host.
