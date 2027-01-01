# Architecture
One app selects one adapter, one owner per system callback and explicit providers.<br>
Keep shared logic and service packages free of UI types.<br>
Check authority before work and recheck it before returning sensitive results.<br>
Use narrow Blood packages and prebuilt native parts to keep edits cheap.<br>
A platform claim requires a tested recipe and a recovery path.

## Essentials

Start with [product gates](PRD.md#success-measures), [Blood evidence](docs/research/BLOOD_CAPABILITIES.md) and the [function map](docs/research/UI_LIBRARIES.md#draft-contract). This is a proposed system. The files below describe future packages. F01–F03 separate the host from logic. F04–F05 enforce capabilities and provider lifetimes. F06–F08 use the matrix. F09–F12 cover iteration, release, budgets and upgrades.

Arrows mean allowed imports or calls. The composition root passes typed ports and registers listeners. An event travelling back along a port never requires a reverse import. The adapter translates the host API to the app-facing protocol.

```mermaid
flowchart TD
  Root[App entry] --> View[App UI code]
  Root --> Adapter
  Root --> Plugins[Selected plugins]
  View --> Logic[Shared app logic]
  View --> UI[Chosen UI library]
  View --> Adapter
  Adapter --> UI
  Adapter --> Contract[Adapter contract]
  Contract --> Core[Golden core]
  Logic --> Core
  Plugins --> Core
  Plugins --> Native[Native bridges]
  Core --> Permissions
  Native --> OS[Operating system or browser]
  UI --> OS
```

First debug a failed request by ID. Check config, effective permissions, provider selection and live window generation in that order. Start with a fake. A missing target, unstable callback owner or exceeded budget blocks the proposed tuple. Never fix one adapter by adding its type to the port.

## Adapter contract

The [operation map](docs/research/UI_LIBRARIES.md#draft-contract) is normative for investigation. Real functions there are building blocks. Composing a manual Window with a Runner-owned window is UNVERIFIED and must never create a second owner. M0-08 through M0-11 and M1-08 own missing mappings. Adapters perform the following operations.

1. Describe a versioned recipe without starting a host. Intersect exact compiler and library pins, target, SDKs, architecture, native archive hashes, assets, permissions, sole owners and supported operations. Fail before side effects.
2. Attach on the host main thread. Register one wake lease and one lifecycle listener. Let the selected host run its loop or accept OS surface callbacks. Return a readiness event after attachment. No polling or nested pump.
3. Reconcile unique window definitions by app ID. Ask the host to create or adopt once. Find returns an opaque ID plus generation. Show or hide only an existing ID. Close allows one host veto, cancels work, revokes handles and emits closed once. Increment generation on recreation. Refuse multiple windows on a single-surface host.
4. A worker moves a typed result into a bounded mailbox. Signal only on empty to nonempty. The owner drains a bounded batch, translates into an app-supplied message or entity callback, then rearms with a lost-wake check. Use Runner.send or WindowSet.tell only on the owner. Drop late results after releasing resources. No app state crosses the wake signal.
5. Borrow a window or view only via a tagged synchronous owner-thread callback. Confirm generation on entry. No retention, reinterpretation of integer IDs, freeing, yield or use after close. Return Unsupported when the host lacks a safe view. Give workers data or revocable IDs.
6. Normalize ready, visible, hidden, suspended, resumed, low-memory, closing and closed. Tag events with scene, monotonic sequence and generation. Deliver validated links after ready. Forward insets with scale, keyboard bounds, system appearance and back progress, cancel or commit. Host acknowledges back once. All UI interpretation remains in app code.
7. Choose exactly one provider for each service at setup. An adapter may wrap a host feature behind the same policy and cancellation port. Disable a competing provider explicitly or reject the recipe. Never let direct host calls masquerade as brokered ones.
8. Stop admission, invalidate leases, cancel children, drain terminal signals, unregister, release native tokens and return to the host. The headless driver replaces OS, clock, wake and permission responses with deterministic queues. It imports no partner library.

**Ownership.** [Evidence and proposals](docs/research/UI_LIBRARIES.md#single-owners) define the routing. Mac host owns NSApp delegate and main menu. Windows host owns pump and quit. iOS shell owns app delegate and scene delegates, keyed by scene. Android shell owns Activity and any JNI_OnLoad. A host-owned notification delegate fans out to subscribers with a single timed reply. One link intake deduplicates cold and warm deliveries. Require a supported hook or block that target. Never swizzle or replace delegates.

**Recipes.** macOS links app frameworks and supplies menu hooks. Windows declares libraries, subsystem and renderer resources. Linux declares loader paths, display protocol, renderer and minimum libc. Web supplies Wasm imports, bootstrap assets and origin policy. iOS supplies the static library, lifecycle host, usage strings and entitlements. Android supplies ABI libraries, registration mode, manifest and Activity. Use signed, pinned prebuilt shells and native bridges. Reject recipes requiring a consumer native source build. Validate linking and resource assembly separately in M0-16.

**Conformance.** Require headless and real startup, window lookup, close veto, cross-thread completion during close, no lost wake, stale handle denial, cold link, duplicate resume, back, keyboard, insets, theme forwarding, overlap, permission denial, failure on unsupported features and shutdown with zero leases. Test every declared target and absent optional capability. Reject unknown major versions. Minor versions add negotiated optional operations only. Freeze v1 after Blood ui and zrowui pass independently and RaktUI passes declared cells. Contract revisions require ADR and migration test.

## Packages and application shape

Use Blood 0.0.30 as a candidate only. [Pin and grant rules](docs/research/BLOOD_CAPABILITIES.md) apply. Keep separate 0.0.28 test roots for partner pins until a common release passes. Use Swift or Objective-C for Apple, Kotlin or Java for Android and C for small ABI shims. Build native assets in producer CI using Xcode, Android SDK/NDK and Gradle, Clang and platform SDKs, MSVC link tools, Linux sysroots, or wasm32 Clang and wasm-ld. Web glue belongs to the host recipe. No extra native language without review.

```text
workspace.blood                explicit compatible members, lock alongside
pkg/golden/                    app, lifecycle, config and service ports
  perm/                        scopes, decisions and audit
  native/                      reviewed ABI packages per platform
  plugin/<name>/               one selected provider, e.g. golden.plugin.tray
  update/                      feed policy and installation
  testing/                     fake services and driver
adapters/contract/             port and conformance
adapters/{blood_ui,zrowui,raktui,webview}/    separate dependency roots
apps/golden-cli/               golden
templates/                     split starters
examples/                      counter, notes and utility
bench/                         paired receipts and budgets
docs/{adr,research}/           decisions and evidence
tools/                         development utilities
```

Give each compiled package its own package.blood. Folder nesting is for navigation. Validate namespace resolution for golden, golden.perm and dotted children before choosing paths in M0-03. Never scan incompatible adapters into the same workspace.

```text
my-app/
  golden.toml
  workspace.blood
  package.lock
  logic/             package.blood, state, tests
  presentation/      app-specific UI and message conversion
  entry/             selected adapter and explicit provider imports
  resources/         declared assets
  release/           reviewed recipes and identity metadata
```

A host swap replaces presentation, entry, selected dependency, recipe, lock and configuration. Recheck grants. Require unchanged logic file hashes. Keep incompatible target manifests in separately locked roots referencing the same logic. No umbrella imports. Enforce the import graph transitively in CI including aliases, test roots and native link inputs. Only adapters, templates and examples in this repository can import UI libraries. The CLI inspects metadata without linking providers.

## Agent loop

1. Pair identical apps and enforce [budgets](PRD.md#success-measures) with the [protocol](docs/research/PERFORMANCE_BASELINE.md).
2. A private body edit should affect only that unit and dependent tests. Signature or layout edits may reach reverse dependents. These are predictions to verify from receipts in M0-01.
3. Setup checks selected imports against the config and lock. Reject an unlisted dependency before compilation. Never discover plugins by loading code.
4. Producer CI publishes immutable per-target archives with source revision, compiler, ABI, licence, digest and provenance. Resolve and verify before development. Native edits rebuild assets only there. Consumers relink on reviewed digest changes.
5. Profile expensive derives, compile-time evaluation and generic instantiations separately with `--self-profile`. Prefer small concrete ports.
6. No edit-time code generation, manifest rewriting or build scripts. Validate config changes as data. Only a changed recipe invalidates that target. Permission expansion or dependency edits require an explicit setup diff.
7. Request development builds explicitly. Keep LTO and profile-guided optimization in measured release CI.
8. Inject deterministic services, clock, event driver and fake permissions. No window, network, signing or device for logic tests.
9. One checkout store per worktree. Keep stores warm. Divide CPU allowance with BLOOD_JOBS. Key trusted CI cache by OS, SDK, target, compiler, ABI, mode and lock. Never restore untrusted writes into release jobs.
10. Every golden command is noninteractive with `--json`, stable codes, fixes and exit status. `golden check` maps changed files to tests and dependent contracts. Broaden on unknown input. Reload only proven edits with a development-only host, otherwise explain and restart.
11. Keep one concern per file with nearby tests. Follow the [agent map](AGENTS.md). The CLI, inspector and reference data ship separately from apps.

## Runtime and API boundaries

Resolve local config, validate mandatory scopes, attach host, restore only essential state and present. Defer logging export, updater, plugin initialization and optional I/O until after the first frame and a real request. No periodic check. Wake on OS events or a user action. In background cancel nonessential work and checkpoint bounded state. Pause optional transfers under data saver and reduce concurrency to one under low power. Coalesce outstanding deadlines. No heartbeat.

Proposed initial limits per process, measured against the memory budget. Allocate on demand. One pool with at most four active workers or available cores if fewer, no dormant plugin threads. Retire at empty. A busy owner drains at most 32 completions or 1 ms per turn. OS-required main-thread callbacks do only bounded dispatch. Move blocking work, including file, database, network and native operations, off that thread. Web uses asynchronous browser operations.

Resource | Hard limit | Overflow
---|---|---
Waiting work and results | 128 each, 256 KiB each | Reserve a terminal slot on admission or return Busy
Lifecycle and links | 32 events, 64 KiB total | Coalesce latest state and reject excess links
Wake and timers | One wake per host, 64 pending deadlines | Group or reject
Plugin leases and windows | 32 plugins, 16 windows | Refuse configuration
Data cache | 1 MB shared | Evict least recent, clear on pressure
Transfers | Four 64 KiB chunks shared | Backpressure, stream to bounded staging
Logs and audit | 256 KiB each in memory, two 1 MB files each | Rotate, count drops, fail closed if mandatory audit unavailable
Snapshot and preferences | 256 KiB snapshot, 1 MB preferences | Reject transaction before replacing
Update and offline cache | One staged and one last-good artifact, 512 MB each | Check quota first, discard incomplete stage
Inspector | 500 redacted entries or 1 MB | Drop oldest and stop recording on detach

Every new queue, cache or log needs a numeric cap and pressure test. Plugin allocations count against the same limits. Large bytes move by ownership or read-only lease. Native caller owns inputs until return unless explicitly transferred. Pair each retained buffer with one matching allocator release on its owner, including failure and cancellation. Never pass borrowed memory across async boundaries.

Example F06 read. Logic asks for a scoped relative path. Core reserves a result, checks the grant and resolves a provider lease. A worker opens relative to an authorized directory, streams chunks and closes the handle. Core checks revocation and generation again, posts one wake and delivers a typed result. App presentation converts it into a host message. Cancellation wins at most once. Only the optional webview crosses a serialized application bridge.

Public surfaces are app lifecycle, config, permission queries, service contracts, typed errors and certified adapter protocol. Mark preview plugins, inspector protocol and reload experimental. Keep ABI, queues, host tokens and backend flags internal. Errors carry stable code, category, operation, target, recoverability, redacted cause, suggested fix and docs link. Distinguish Unsupported, Denied, Revoked, Invalid, Busy, Cancelled, Unavailable and Integrity. No silent fallback.

## Versioned data

Every record below requires integer schemaVersion = 1. Reject unknown major versions, unknown keys, duplicate keys and invalid UTF-8. Limit metadata to 256 KiB, nesting to 16 and lists to 256 entries unless tighter above. Fields are required unless a default is given. IDs are bounded ASCII identifiers. Digest means 64 lowercase SHA-256 hex characters. Cross-check identities and pinned digests before use.

Record | Fields and defaults | Validation
---|---|---
golden.toml | id reverse-domain string, name string, version semver, ui string, targets string list, windows Window list default empty, plugins and permissions ID lists default empty, flavor string default dev, channel string default stable | Exactly one adapter, nonempty unique reachable targets, known references, distinct release identities
Permission | id, plugin, operation strings, scopes Scope list default empty, consent enum default deny, purpose string | Empty grants nothing, require purpose before OS prompts
Scope | kind path, host or command, value string, modes list default empty, args list default empty, expiry timestamp optional | Absolute approved root or exact origin or helper ID, no implicit wildcard, reject expired
Plugin | id, version semver, contract major integer, targets list, operations list, permission IDs and native assets default empty | Unique provider per operation, digest and ABI per native asset
Adapter | id, version semver, contract major integer, Blood pins list, library revision string, recipes map by target, optional operations default empty | Each recipe lists SDK floor, owners, assets, hashes and links, no duplicate entry point
Window | id, title string, width and height positive integers default 800 and 600 logical units, visible boolean default true, role enum default main | Unique IDs, host limits, reject unsupported extra windows
Update feed | app, channel, target, version, sequence u64, expiry UTC, key ID, artifact URL, digest, length u64, signature bytes in envelope, delta list default empty | Verify exact payload bytes before policy use, HTTPS only, monotone sequence, signed base and result for deltas
Artifact | app, version, target, format, flavor, revision, compiler, SDK, adapter, lock digest, length u64, payload digest, SBOM reference, signing receipt optional for dev | Match build inputs, require distribution proofs before publication
Preferences | key string, value typed scalar or bytes, revision u64 default 0 | Compare revision and atomically replace within quota
SQLite migration | database ID, from and to integers, checksum digest, ordered statements list | Start at zero, advance one per transaction, verify history and back up before destructive work

Use a separate transactional version ledger for SQLite. Roll back on failure and preserve the previous compatible snapshot. Store secret references only. Browser notes use the scoped browser store and explicit export, without requiring SQL.

## Security

Threats include untrusted files, links, browser content, compromised feeds, dependency changes and accidental privilege expansion. Trust the selected shell, reviewed linked code and OS. Blood package restrictions bound declared access. [Workspace caveats](docs/research/BLOOD_CAPABILITIES.md#what-a-workspace-buys-us) apply. They cannot sandbox malicious in-process native code or prevent a dependency from misusing a passed service. Runtime policy controls Golden entry points only.

Default deny. Intersect app grant, plugin declaration, operation, window, current OS consent and scope on every call. Never grant from a prompt alone. Recheck after resume and before delivery. Use host-owned OS prompts on phones. Audit decision, reason and request ID without sensitive values. Resolve paths relative to leased roots with symlink-safe opens. Validate HTTPS origin, port, redirects and resolved destinations. Refuse when enforcement is unavailable. Constrain helpers by bundled identity, digest, fixed argument grammar, environment, time and output. No interpreter strings. Store secrets in system vaults or refuse. Validate link scheme, associated host, normalized path and bounded parameters. Reject ambiguous encodings and replay.

Treat webview origins as untrusted. Bind a local allowlist and per-navigation session to schema-checked, size-limited verbs. Revoke on navigation. No arbitrary evaluation or remote native access. Browser Web uses platform HTTPS with documented policy limits. Native crypto and TLS may use only crypto.awslc and tls.awslc after assurance review. Never substitute unaudited layers. Pin all dependencies and CI actions, review source and notices, require SBOM and provenance. Separate signing from untrusted builds.

## Service matrix

Planned implementations only. Native means OS or browser facility. Emulated means a documented restricted equivalent. Unsupported and later return typed Unsupported before work. Query availability first. Missing runtime prerequisites also return an explicit reason. Validate every operation individually even when grouped. Linux desktop actions depend on compositor, portals and installed services. Browser paths are sandbox-local. Browser HTTP uses platform transport and refuses policies it cannot enforce. Phone surface events and desktop window actions remain host-owned.

Service | macOS | Windows | Linux | Web | iOS | Android
---|---|---|---|---|---|---
Lifecycle, links, back or quit, launch input | native | native | native | emulated | native | native
Service events, cancellation, state restore | native | native | native | emulated | native | native
Scoped files and app paths | native | native | native | emulated | native | native
Preferences | native | native | native | emulated | native | native
SQLite and migrations | native | native | native | unsupported | native | native
HTTP, WebSocket, transfers | native | native | native | emulated | native | native
Secret store | native | native | native | unsupported | native | native
Clipboard, URL opener | native | native | native | emulated | native | native
Open local file externally | native | native | native | unsupported | native | native
Coarse OS information, logs | native | native | native | emulated | native | native
Power and pressure hints | native | native | native | emulated | native | native
Menus, drag and drop | native | native | native | unsupported | unsupported | unsupported
File panel and confirmation | native | native | native | emulated | native | native
Tray, shortcuts, geometry | native | native | native | unsupported | unsupported | unsupported
Single instance, login, associations | native | native | native | unsupported | unsupported | unsupported
Bundled helpers, controlled relaunch | native | native | native | unsupported | unsupported | unsupported
Badge and progress | native | native | later | unsupported | unsupported | unsupported
Local notifications | native | native | native | later | native | native
Push | later | later | later | later | native | native
Safe areas, keyboard, back gesture | unsupported | unsupported | unsupported | emulated | native | native
Haptics, biometric authorization | unsupported | unsupported | unsupported | unsupported | native | native
Camera, photo, scan, share, location | later | later | later | later | native | native
NFC | unsupported | unsupported | unsupported | unsupported | later | later
History and offline web cache | unsupported | unsupported | unsupported | native | unsupported | unsupported
Direct signed updates | native | native | native | unsupported | unsupported | unsupported
System webview adapter | native | native | native | unsupported | unsupported | unsupported

## Delivery

`golden build` resolves one target and flavor. `golden bundle` consumes the immutable artifact record. Compare Zroship with native tools in [M0-14](docs/research/FRAMEWORK_PARITY.md#evidence-and-reuse). Keep the CLI and trust policy independent. Default to generic x64 pending compatibility and cost measurements. Profile each release setting in CI. No phone self-update. For M1 use a fixed starter identity and single window from a locked recipe. M2 uses the same resolver from command fixtures. M3 validates external configuration and M8 wires the full bundle CLI.

- macOS produces .app and .dmg. Sign nested components first, notarize, staple and inspect on a clean host.
- Windows produces .exe and MSI. Timestamp and verify binary and installer signatures. Test repair and uninstall.
- Linux produces .deb, .rpm and AppImage. Publish signed provenance and verify repository or direct-install ownership before updating.
- Web publishes a static HTTPS bundle with hashed assets and atomic cache promotion.
- iOS exports a provisioned .ipa through Xcode. Android exports .aab and test .apk with separate upload credentials. Verify entitlements, manifest and store requirements at submission. Require a human for signing, uploads and publication.

Use isolated stable and beta keys and monotonic counters per app, channel and target. Pin initial trust. Require old and new authorization for rotation, with separate offline recovery approval for revocation. Verify envelope, expiry, channel, version and sequence before downloading. Protect highest accepted state outside the replaceable app. Resume only against the same entity. Bind patch base, maximum expanded length and final digest. Fall back only to a verified full payload. Verify OS identity again, journal stage and atomic swap, then wait for a healthy launch. On interruption restore only the recorded last-good digest. Never lower the acceptance floor. Keep data backward-readable across the rollback window. Defer incompatible migrations. Use store updates for store builds and never overwrite a system-managed installation.

## Verification and upgrades

PRs run scoped check, lint, unit and fake tests, graph and schema checks, deterministic property cases, affected conformance, development builds and dedicated regression gates from M2. Nightly runs all adapters, real-window smoke, devices, browser engines, bounded fuzzing of parsers and bridges, examples, docs compilation and extended profiling. Release requires clean locked builds, full conformance, signed install and recovery drills, real hardware including old devices, eight-hour soak, security and accessibility review, migration rehearsal and human approval. Archive traces even for failed runs. No silently skipped target.

Use [ADRs 0001–0011](docs/adr/) for policy, [the plan](IMPLEMENTATION_PLAN.md) for execution and [PRD gates](PRD.md#success-measures) for release. Each breaking change needs migration notes, a tested rewrite where feasible and an explicit manual path otherwise.

## Open questions

Can both hosts expose revocable wake leases without patches? Can each target link a prebuilt shell with no native source compilation? Will the binding review permit production use? Keep affected cells blocked until evidence arrives.
