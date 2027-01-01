# Framework parity
Prioritize diagnosis, explicit authority and shipping a recoverable app.<br>
Use Tauri’s catalog as a checklist and Flutter’s tools as workflow examples.<br>
Preserve typed calls in native apps.<br>
Keep webview-specific policy inside the optional adapter.<br>
The decisions below are scope, not claims of implementation.

## Evidence and reuse

Read the [Tauri catalog](https://v2.tauri.app/plugin/), [plugin inventory](https://github.com/tauri-apps/plugins-workspace/blob/2c5d42847308821415df8404225f324ddfaaa855/README.md), [capability type](https://github.com/tauri-apps/tauri/blob/f93b5893c0f6072e554313135b30531ed0e05ab3/crates/tauri-utils/src/acl/capability.rs), [frontend options](https://v2.tauri.app/start/frontend/) and [security process](https://github.com/tauri-apps/tauri/blob/f93b5893c0f6072e554313135b30531ed0e05ab3/SECURITY.md). Apply window-specific permissions with narrower resource scopes. Replace frontend build integration with adapter recipes. Borrow private disclosure and explicit supported-version policy. Require reviewed releases with migration notes and a tested plugin matrix. Popularity ordering is a product hypothesis for M7 trials.

Read [Zroship MIT](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/LICENSE), [outputs](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/README.md), [identity handling](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/release/sign.blood), [notarytool submission and stapling](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/pkg/release/notary.blood#L54) and [update protocol](https://github.com/StringNick/zroship/blob/0f4a4646ea5a33c20a431193880a6e665561f1b7/docs/updater.md). The latter describes minisign over exact feed bytes, a macOS app installer, delta chains with full fallback, tree and Apple identity checks and backup retirement. Verify Windows signing, Linux recovery, maintenance, format stability and redistribution before reuse. Read [Tauri macOS signing and notarization](https://github.com/tauri-apps/tauri/blob/f93b5893c0f6072e554313135b30531ed0e05ab3/crates/tauri-bundler/src/bundle/macos/sign.rs), [Windows SignTool](https://github.com/tauri-apps/tauri/blob/f93b5893c0f6072e554313135b30531ed0e05ab3/crates/tauri-bundler/src/bundle/windows/sign.rs) and [updater verification](https://github.com/tauri-apps/plugins-workspace/blob/2c5d42847308821415df8404225f324ddfaaa855/plugins/updater/src/updater.rs#L902). The [updater guide](https://v2.tauri.app/plugin/updater/) describes signed artifacts. A stock delta path is UNVERIFIED. No tools run. M0-14 compares identical signed fixtures and interrupted installs. Prefer a replaceable Zroship packaging subprocess only. Keep feed trust, replay state and recovery under Golden’s control. Never assume minisign compatibility with the approved wrappers.

## Tauri decisions

Each line is a proposed commitment. Platform limits are in the [matrix](../../ARCHITECTURE.md#service-matrix).

Feature | Decision | Reason
---|---|---
Autostart | v1 | Explicit desktop login opt-in
Barcode scanner | v1 | Bound camera access to one scan
Biometric | v1 | Authorize a local action on phones
Clipboard | v1 | Copy on an explicit gesture
App CLI arguments | v1 | Deliver validated launch arguments
Deep linking | v1 | Route one validated destination
Dialog | v1 | Use host file and confirmation panels
File system | v1 | Constrain roots before opening files
Geolocation | v1 | Request one foreground fix
Global shortcut | v1 | Release desktop registrations at exit
Haptics | v1 | One phone action at a time
HTTP client | v1 | Enforce HTTPS host rules
Localhost server | not needed | Avoid an extra listening service
Logging | v1 | Bounded redacted diagnostics
NFC | later | Device and entitlement proof pending
Notifications | v1 | Local opt-in delivery
Opener | v1 | Filter schemes and paths
OS information | v1 | Coarse details for support
Persisted scope | later | Revocation needs portable evidence
Positioner | v1 | Restore visible desktop bounds where allowed
Process | v1 | Clean exit and controlled relaunch only
Shell | later | Arbitrary interpreters exceed command policy
Single instance | v1 | Route second desktop launch
SQL | v1 | Native SQLite with migration rollback
Store | v1 | Small preferences on six targets
Stronghold | later | Prefer system secret stores to a vault
Updater | v1 | Signed direct desktop installs only
Upload | v1 | Stream with cancellation
WebSocket | v1 | Bound live sync
Window state | v1 | Restore geometry after monitor changes
System tray | v1 | Native desktop status actions
Window customization | belongs to the UI library | Host chrome and appearance stay with the UI
Native menus | v1 | Share OS command routing
Sidecars | v1 | Allow only named bundled helpers
Capabilities, scopes and mobile plugins | v1 | Same policy for native and adapted providers
Scaffold, CLI and templates | v1 | Three-command onboarding
Bundling, signing and notarization | v1 | Reproducible release receipts
Security reports and release guides | v1 | Private triage and explicit supported pins
Frontend selection | v1 | Choose one adapter per app
JavaScript IPC and origin isolation | later | Only if the optional desktop webview graduates
Rust and npm command wrappers | not needed | One CLI owns the workflow

## Flutter decisions

Read [doctor](https://github.com/flutter/flutter/blob/76aae2c85f0db7946145c2f87d53d25303c6ba48/packages/flutter_tools/lib/src/doctor.dart), [reload source](https://github.com/flutter/flutter/blob/76aae2c85f0db7946145c2f87d53d25303c6ba48/packages/flutter_tools/lib/src/run_hot.dart), [federated plugin guidance](https://docs.flutter.dev/packages-and-plugins/developing-packages), [reload limitations](https://docs.flutter.dev/tools/hot-reload), [flavors](https://docs.flutter.dev/deployment/flavors) and [upgrade guidance](https://docs.flutter.dev/release/upgrade). Keep provider separation and explain restart reasons. No Flutter runs here.

Feature | Decision | Reason
---|---|---
Tool and doctor | v1 | Diagnose each adapter and SDK separately
Device discovery, run and attach | v1 | Select a device by stable ID
Hot reload and restart | v1 | Preserve state only across proven safe edits
DevTools logs, calls and performance | v1 | Attribute latency and idle cost to providers
Widget inspector | belongs to the UI library | Only the host knows its tree
Dart VM service and isolate debugging | not needed | No Dart runtime
Platform channels | not needed | Typed native calls avoid channel serialization
Federated plugins | v1 | Separate interfaces from platform implementations
Build flavors | v1 | Keep test identity separate from production
Channels and upgrade guides | v1 | Pin toolchains and preview migrations
Integration driver and editor setup | v1 | Repeat device checks without manual steps
Asset bundling | v1 | Include only declared resources
Hosted package registry | later | Start with pinned sources

## Open questions

Can Zroship meet all direct-install recovery tests? Which tools reduce measured agent wait time most? M0-14 and M7-14 decide.
