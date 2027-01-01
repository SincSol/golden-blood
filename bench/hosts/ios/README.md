# M0-10 · iOS scene and callback ownership

Recommendation for ADR 0002 — let each selected shell retain the app entry point, scene ownership and system completion handlers. Provide a detachable event listener per scene generation. Deactivate the listener before releasing its references. A delegate that accepted a system completion remains responsible for calling it exactly once, even if an app listener disappears.

## Map from the pinned sources

| Responsibility | Blood UI | zrowui |
| --- | --- | --- |
| Entry point | The [view controller](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/ios/BloodViewController.h#L4) accepts callbacks from the embedding app. That app must supply its scene delegate. | [ZhAppDelegate chooses ZhScene and owns main](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/ios/host_ios.m#L459). Keep that owner. |
| Cold and warm links | The controller object does not supply a scene link handler. Route both paths through the embedding app. | [Scene connection](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/ios/host_ios.m#L397) takes launch URLs before starting the app. The same helper receives later URLs. Buffer validated events until the listener attaches. |
| Safe area and keyboard | [viewDidLoad](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/ios/BloodViewController.m#L1120) constrains the surface to safe edges and the keyboard guide. Avoid a second inset. | [ZhView](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/ios/host_ios.m#L108) observes keyboard frame and hide notifications, updates safe areas and removes observers in dealloc. |
| Background | [BloodSurface](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/ios/BloodViewController.m#L367) listens for app-wide state changes. [Suspend](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/ios/BloodViewController.m#L456) pauses the display link. [Dealloc](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/ios/BloodViewController.m#L389) closes the handle. Carry scene identity separately. | [ZhScene](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/ios/host_ios.m#L415) reports background and takes the Metal surface. Foreground restores it. Treat background and disconnect as separate events. |
| Notification completion | No notification-center delegate appears in this controller. The embedding app must bind the notification owner. | [ZhNotices](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/c/zh_apple_notices.m#L105) handles presentation and response completions. [ZhAppDelegate](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/ios/host_ios.m#L451) separately handles background push when enabled. Never call the same completion from a plugin. |

[ZhScene checks a global window](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/ios/host_ios.m#L399) before accepting a connection. The compiled object had no sceneDidDisconnect: implementation. A recreation test must determine whether this loses events. Propose an upstream lifecycle hook with a disconnect token and per-scene identity. Until verified, do not advertise multiple simultaneous scenes or reliable reattachment.

## Reproduce

Run on a Mac with the iOS SDK and clean checkouts of Blood c28f09053cb2fdabfd3bd6ee6aa8222ad3614309 and zrowui 82a923a3f997e45214d17cb4e84adb0e420b96d8. The [host job](../../../.github/workflows/ios-host.yml) uses the same commands.

```sh
python3 -B bench/hosts/ios/check.py "$BLOOD_SOURCE" "$ZROWUI_SOURCE"
python3 -B bench/hosts/ios/trace.py --self-test
```

On macOS arm64 with iPhoneOS SDK 26.5 and deployment target 17.4 the object check verified 5 controller, 10 host and 4 notification definitions. It enabled the push code path at compile time. No entitlements, signed app, push delivery or live system registration were tested. The synthetic checker accepted both the notification-only and full scenario controls. It rejected 18 invalid traces including a duplicate completion and delivery to a retired listener.

## Device gate

UNVERIFIED for both shells. CoreSimulator was unavailable locally. In each shell trace one logical scene across two successive connections. Launch with a synthetic link, show and hide the keyboard and send another link. Verify a single handoff per link, no double inset and removal of the first listener. Deliver a notification, enter background with its completion pending, disconnect, reconnect and deliver another notification. A delayed completion may finish for the old generation. No app event may reach the retired receiver.

Capture only the action, generation and an opaque test ID separated by spaces. Record the actual order at the delegate, listener removal and completion sites. Use distinct IDs of 1 to 16 ASCII letters, digits or underscores. Retain the original ID for a matching handoff or completion. Never log URLs, notification contents or device identifiers.

Run `python3 -B bench/hosts/ios/trace.py --scenario FILE` separately per host. This synthetic example exercises the controlled order. A different but valid OS sequence may need another test. Never reorder events to make a trace pass.

```text
attach 1 -
cold 1 c
handoff 1 c
show 1 -
hide 1 -
warm 1 d
handoff 1 d
deliver 1 a
background 1 -
detach 1 -
attach 2 -
complete 1 a
deliver 2 b
complete 2 b
detach 2 -
```

Use `cold` and `warm` at link intake, `handoff` at app delivery and `show` and `hide` at keyboard visibility changes. Confirm safe-area and keyboard geometry separately. The checker cannot see the view bounds. Record `deliver` when accepting notification work, `complete` when returning to the system and `detach` when retiring the listener. Keep the pending system completion with the original delegate. Only that completion may arrive from generation one after replacement. Do not delay actual system callbacks to manufacture a test result. Use controlled test notifications.

The older `--trace FILE` mode checks notification pairing alone. It omits the six link and keyboard rows and allows early completion. GB720 identifies a malformed or invalid transition. GB721 means required evidence is missing. Neither mode can detect omitted observations. Keep [#12](https://github.com/SincSol/golden-blood/issues/12) open pending both real traces.
