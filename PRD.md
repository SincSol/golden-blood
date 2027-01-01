# Golden Blood product requirements
Golden Blood is an application framework for Blood. It supplies no UI library.<br>
A developer chooses one host and shares the same app logic across targets.<br>
The framework owns services, permissions, developer tools and delivery.<br>
After safety, optimize agent iteration, device cost and user latency in that order.<br>
Propose MIT pending approval. This plan authorizes no release.

## Overview

A window demo leaves a team to solve service access, build hosts, signing and upgrades repeatedly. Golden Blood should let a developer start a Blood app, connect a chosen UI library to typed services and ship through one CLI. An adapter translates window configuration, platform events and build needs. App logic stays independent of the host. A target is available only when the whole combination has passed its checks.

## Users and roles

User | Goal | Friction
---|---|---
Blood desktop developer | Install a signed utility | Rebuilding OS integrations
Small cross-device team | Ship shared logic on desktop and phones | Different lifecycle and permission rules
Tauri, Electron or Flutter developer | Evaluate migration on a real workload | Unclear packaging and plugin gaps
Coding agent | Verify a small change quickly | Repeated full builds and ambiguous diagnostics

Role | Can do | Needs
---|---|---
App developer | Select host, services and targets | A reproducible lock and explicit costs
Plugin author | Supply typed providers | Fakes, grant rules and bridge tests
UI library author | Maintain an adapter | Versioned contract and conformance receipts
Maintainer | Review contracts and pins | Regression history and migration evidence
Release manager | Approve signing and channels | Provenance, revocation and recovery drills
App user | Grant, refuse and update | Clear consequences and recoverable state
Coding agent | Edit and check one task | Stable JSON, local tests and a small file map

## MVP scope

M1 proves launch. M4 is the first private app MVP. The following musts block a supported v1 release. A platform promise covers only the supported cells in the [service matrix](ARCHITECTURE.md#service-matrix).

Feature | User value | Priority | Target platforms
---|---|---|---
F01 Choose a single host | Avoid lock-in | must | All within tested host coverage
F02 Launch on six targets | Reach one codebase’s users | must | All within tested host coverage
F03 Keep shared logic portable | Replace a host without rewriting business rules | must | All within tested host coverage
F04 Bound authority | Refuse unauthorized side effects | must | All within tested host coverage
F05 Compose typed plugins | Add only selected services | must | All within tested host coverage
F06 Persist and sync notes | Recover offline edits | must | All within tested host coverage
F07 Integrate desktop services | Use OS entry points | must | Desktop
F08 Integrate phones and browsers | Handle interruptions and permission changes | must | iOS, Android, Web
F09 Support the agent loop | Check work locally and diagnose failures | must | All within tested host coverage
F10 Deliver signed releases | Install and recover authentic artifacts | must | All, direct updates desktop only
F11 Protect resource budgets | Avoid paying for idle features | must | All within tested host coverage
F12 Document and migrate | Upgrade with reproducible examples | must | All within tested host coverage
F13 Delta downloads | Reduce bandwidth | should | Direct desktop
F14 Plugin cost inspector | Explain runtime overhead | should | All development hosts
F15 Optional webview | Migrate web frontends | could | Desktop

## Acceptance

- F01 Given two configured hosts, when doctor runs, then it refuses the conflict before compile and suggests one valid selection.
- F02 Given the counter, when launched on all six targets, then increment, suspend or hide, resume and close complete once per event.
- F03 Given a working app, when the developer switches its UI library, then no file in the shared logic package changes.
- F04 Given a missing or revoked permission, when file, network, helper or secret access is attempted, then no provider runs and one redacted refusal explains why.
- F05 Given one selected and one unlisted plugin, when building and calling the selected service twice, then only it appears in receipts and starts once during the lease.
- F06 Given a saved note, when sync is interrupted and the app restarts, then the last committed version remains readable on all six targets.
- F07 Given two desktop hosts, when the utility checklist runs on each OS, then every promised action passes and every unavailable action returns a typed reason.
- F08 Given a suspended phone or hidden tab, when authority changes before resume, then stale work stops and a new request checks current authority.
- F09 Given a clean supported setup, when an agent creates, checks and runs an app, then at most three commands suffice with no build file edits and machine-readable errors.
- F10 Given a release candidate, when each artifact is validated, then the approved distribution chain verifies and interrupted desktop updates recover without accepting a downgrade.
- F11 Given paired traces, when a budget fails, then CI blocks promotion and links the raw difference.
- F12 Given a clean checkout, when published guides and an upgrade run in CI, then snippets compile, exports are documented and manual changes have migration notes.

## UI library support

This is the intended release tier. Today all cells are planned. [Evidence](docs/research/UI_LIBRARIES.md) distinguishes upstream partial results. Official means maintained here with blocking conformance on every declared tuple. Community means a named outside maintainer and published passing receipts, without a core support SLA. Until that exists the cell stays planned. Planned means no working promise. A licence is mandatory before any BloodUI integration.

Host | macOS | Windows | Linux | Web | iOS | Android
---|---|---|---|---|---|---
Blood ui | official | official | official | official | official | official
zrowui | official | official | official | official | official | official
RaktUI | community | community | community | community | planned | planned
BloodUI | planned | planned | planned | planned | planned | planned
System webview | planned | planned | planned | planned | planned | planned

## Platform promise

Proposed floors derive from [compiler evidence](docs/research/BLOOD_CAPABILITIES.md) and [host prerequisites](docs/research/UI_LIBRARIES.md). The highest tested floor wins. A supported tuple pins compiler, SDK, adapter, plugins, CPU and OS. Require a clean build, real launch and input, lifecycle, denial, conformance, packaging, recovery where applicable and performance receipts. Missing evidence blocks that claim. Windows remains experimental until these pass.

- macOS 15 arm64 requires verified app identity and stapled direct distribution.
- Windows 10/11 x64 requires signed install, repair and uninstall.
- Linux x64 targets glibc 2.27 at compiler level. Certify a specific distribution and display server per host. Check Vulkan and loader dependencies. Arm64 needs real-device promotion.
- Web targets current and previous stable Chromium, Firefox and Safari at cut. Record exact versions. Require HTTPS, Wasm, reload, storage refusal and offline tests.
- iOS 17.4 arm64 requires scene recreation and TestFlight evidence.
- Android API 28 arm64 requires recreation, back and internal track evidence.

## Success measures

Reference candidates pending owner confirmation, not an inventory. Use a MacBook Air M2 16 GB for loop gates, a Windows 11 x64 PC, Ubuntu 24.04 on an older ThinkPad T480, Pixel 8, low-cost Moto G Play 2024 and iPhone SE 3. Confirm actual RAM, versions and arm64 userspace before adoption. Use a device lab for gaps if approved. Absent hardware means UNVERIFIED. Never substitute emulators for energy or release claims.

[Measurement protocol](docs/research/PERFORMANCE_BASELINE.md) defines paired warm p95, attribution and raw output. M0 measures bare costs, M1 pairs, M2 blocks regressions and M9 enforces final limits. Report deltas and losses against matched Tauri and Flutter scenes. A miss blocks the affected gate. Reproduce, bisect, remove work or defer the feature. Record tradeoffs in an ADR. Only named, approved, expiring performance exceptions may ship with disclosure. No safety exception.

1. Agent wait time. Check ≤0.5 s, headless test ≤3 s, visual reload ≤3 s, development build ≤5 s. Release tracked only in CI. Added check ≤0.1 s and rebuild ≤10%. Repeat check at 50 packages and 100,000 lines. Gate M2-12 and M9-04.
2. Device use. Zero attributable wakes and 0% attributable CPU over ten minutes. Added memory ≤5 MB and no retained growth over eight hours. Added stripped binary ≤2 MB without plugins. Use decimal MB. Publish per-host and per-plugin costs, including webview helpers. Gate M2-13 and M9-02.
3. App response. Added launch to first frame ≤20 ms. Framework time ≤10 microseconds per service call excluding OS work. Zero attributable missed frames in standard scenes. Block higher instruction, allocation or copy counts on fixed workloads. Gate M2-13 and M3-09.
4. Verify one unchanged logic package with three libraries. One sample must run on all six targets with one library and desktop plus Web with two. First window takes ≤3 commands. Every official tuple passes conformance.
5. Exercise every [v1 parity commitment](docs/research/FRAMEWORK_PARITY.md), refusal before privileged access, signed resumable updates and tamper, downgrade and interruption cases. Zero known open crash or data-loss bugs. Run all examples, compile all guide code, document every public function and require notes plus rewrites where feasible for every break.

## Exclusions from v1

1. Widgets, layout and rendering belong to hosts.
2. Our own UI library would dilute attachment testing.
3. Mixed UI libraries create competing loop owners.
4. Runtime-loaded plugins undermine review of linked authority.
5. App themes and design systems constrain host choice.
6. TV requires separate input and deployment coverage.
7. Watches require separate energy and lifecycle gates.
8. A visual builder requires an app UI model.
9. Hosted cloud services add an operations burden.
10. A marketplace needs a trust and moderation service.
11. Intel Macs lack a planned real-host lane.
12. Windows ARM lacks equivalent verification.
13. Arbitrary shell execution has excessive authority.
14. Phone self-update bypasses the selected store delivery model.

## Risks

Risk | Likelihood | Impact | First warning | Response
---|---|---|---|---
Rebuild growth | high | high | Leaf edits relink dependencies | Isolate packages and profile receipts
Blood drift | high | high | Pin or rewrite fails | Hold prior lock and publish migration
Host drift or abandonment | medium | high | Missed compatibility run | Freeze tuple and offer host migration
Competing owners | high | high | Double callback | Reject recipe and request a host hook
Windows maturity | high | high | Driver or installer failures | Keep experimental until real PC passes
Unaudited bindings | high | critical | Missing assurance | Block production pending independent review
Store review change | medium | high | Rejected test upload | Recheck submission rules and remove disputed feature
Device gaps | high | high | Simulator-only row | Arrange approved lab or withhold support
Maintainer capacity | high | high | Unreviewed provider queue | Narrow promised tuples before beta

## Release meaning

0.x pins an exact matrix and may break with migration notes. Beta freezes a candidate contract on that matrix, requires external trials and keeps explicit pre-release caveats. A planning horizon named v1 does not authorize a stable tag. Require Blood’s published backward compatibility commitment covering the supported API, ABI and migration window, demonstrated across two supported releases, plus all gates before Golden Blood 1.0. Until then release only pre-1.0 builds.

## Open questions

Which devices are available, including an older one? Can a lab fill missing phone coverage? MIT remains proposed until approval.
