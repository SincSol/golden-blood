# AppKit menu attachment

[The counter](../../../examples/counter/macos/main.blood) uses the existing
[Blood app delegate and menu](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/mac/shell_mac.m#L2813).
Only attach after opening the first runner window. Add one target-action
item to the existing app submenu. Post a wake with no user data. The
runner drains one pending action on the owner thread. Reject duplicate
installation, delegate replacement, menu replacement and stale dispatch.
Remove just the owned item before runner shutdown. The marker 60004 is
private to this test app.

With Blood 0.0.30 and a clean disposable checkout of the commit above,
set BLOOD_SOURCE to the checkout. From the Golden repository run

```sh
mkdir "$BLOOD_SOURCE/apps/mac_counter"
cp -R examples/counter/logic "$BLOOD_SOURCE/apps/logic"
cp examples/counter/macos/main.blood adapters/blood_ui/macos/menu.m adapters/blood_ui/macos/package.blood "$BLOOD_SOURCE/apps/mac_counter/"
cd "$BLOOD_SOURCE"
xcrun clang -fobjc-arc -Wall -Werror -fsyntax-only apps/mac_counter/menu.m
blood check apps/mac_counter/main.blood
blood test apps/mac_counter/main.blood -k "no application means"
blood build --dev mac_counter.main -o mac-counter
./mac-counter
```

The Objective-C syntax check, Blood check, one focused test and development
link passed on macOS 26.6.2 arm64. Live execution returned 11 before
opening a window with IOSurfaceSharedEventAddEventListener failure
10000003. Menu lifetime, visibility and timing remain UNVERIFIED.
On a display host confirm two hide and show cycles, a single increment
and quit. Codes 12–14 indicate menu attachment or identity failure.
15–18 indicate action, delivery or shutdown failure. This integration
fixture is separate from the normal developer edit loop.
