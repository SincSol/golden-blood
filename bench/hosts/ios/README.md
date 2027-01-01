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

## Unsigned link check

From the repository root run `python3 -B bench/hosts/ios/unsigned.py "$BLOOD_SOURCE" "$ZROWUI_SOURCE"`. Use the same clean revisions as above. [The test](unsigned.py) passes `-no_adhoc_codesign` to the linker and rejects a code signature load command. It uses [link-only placeholders](link_fixture.c) in a temporary directory. These programs cannot exercise an app.

On macOS 26.6.2 with Xcode 26.6 and SDKs 26.5, all four arm64 links passed for deployment target 17.4. Both the device and simulator builds exposed one main function each. The Blood controller and surface linked with an embedding main and the Metal backend. zrowui supplied its own main, app delegate, scene and notification classes. Linking an extra embedding main into zrowui failed with a duplicate symbol on both targets. Keep the existing app entry point. Register listeners through an agreed hook.

## Reconnection risk

In the pinned [connection handler](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/ios/host_ios.m#L397), a non-null global window exits before processing launch URLs. On this compiler the optimized device and simulator output both showed one write to the [global window](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/host/ios/host_ios.m#L43). The write installed the new window. Neither output showed a reset. In both cases the non-null branch went directly to the return block, skipping `take_links`. This predicts a missing handoff **if UIKit reconnects in the same process with the previous window retained**. No live loss was observed.

To review, set `OUT` to a fresh temporary directory. Inspect the load, conditional branch and return in each output. Follow the non-null edge by its label. Compiler block numbers may change.

```sh
for sdk in iphoneos iphonesimulator
do
  target=arm64-apple-ios17.4
  if [ "$sdk" = iphonesimulator ]; then target="$target-simulator"; fi
  xcrun --sdk "$sdk" clang -target "$target" -std=c23 -fblocks -fobjc-arc \
    -DZH_USE_PUSH=1 -O1 -S -emit-llvm "$ZROWUI_SOURCE/pkg/host/ios/host_ios.m" -o "$OUT/$sdk.ll"
  grep '@g_window' "$OUT/$sdk.ll"
  sed -n '/^define .*willConnectToSession/,/^}/p' "$OUT/$sdk.ll"
done
```

Proposed upstream change for review only — give the owning scene a disconnect hook. Retire its input and surface listeners, release the old global window only if it still belongs to that scene, and leave the existing app bootstrap intact. On reconnect deliver the new launch URL once. A late disconnect from an older scene must leave the new window untouched. Keep the original notification completion with its delegate. No partner source changes or upstream requests were made.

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
