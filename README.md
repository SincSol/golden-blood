<div align="center">

<img src="docs/assets/golden-blood-hero.gif" alt="Golden Blood — Your UI. Our foundation. An application framework for Blood targeting desktop, web and mobile. A hollow pixel-art golden droplet on a clean charcoal background." width="1200">

# Golden Blood

**Your UI. Our foundation.**

An application framework for [Blood](https://github.com/anomalyco/blood).<br>
Choose your UI library. Share your app logic. Build toward six platforms.

[Vision](#why-golden-blood) · [Architecture](#how-it-fits-together) · [Performance](#performance-is-a-budget-not-a-slogan) · [Roadmap](#roadmap) · [Contribute](#get-involved)

[![GitHub stars](https://img.shields.io/github/stars/SincSol/golden-blood?style=flat-square&labelColor=272115&color=f0bc42)](https://github.com/SincSol/golden-blood/stargazers) [![GitHub forks](https://img.shields.io/github/forks/SincSol/golden-blood?style=flat-square&labelColor=272115&color=f0bc42)](https://github.com/SincSol/golden-blood/forks) [![Open issues](https://img.shields.io/github/issues/SincSol/golden-blood?style=flat-square&labelColor=272115&color=f0bc42&label=issues)](https://github.com/SincSol/golden-blood/issues) [![Open pull requests](https://img.shields.io/github/issues-pr/SincSol/golden-blood?style=flat-square&labelColor=272115&color=f0bc42&label=pull+requests)](https://github.com/SincSol/golden-blood/pulls)

[![Source lines](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FSincSol%2Fgolden-blood%2Fmain%2Fdocs%2Fmetrics%2Fsource-lines.json)](docs/metrics/README.md) [![Contributors](https://img.shields.io/github/contributors/SincSol/golden-blood?style=flat-square&labelColor=272115&color=f0bc42)](https://github.com/SincSol/golden-blood/graphs/contributors) [![Last commit on main](https://img.shields.io/github/last-commit/SincSol/golden-blood/main?style=flat-square&labelColor=272115&color=f0bc42)](https://github.com/SincSol/golden-blood/commits/main) [![Code size in bytes](https://img.shields.io/github/languages/code-size/SincSol/golden-blood?style=flat-square&labelColor=272115&color=f0bc42&label=code+size)](https://github.com/SincSol/golden-blood)

[![Desktop CI](https://img.shields.io/github/actions/workflow/status/SincSol/golden-blood/desktop.yml?style=flat-square&labelColor=272115&branch=main&event=push&label=Desktop+CI)](https://github.com/SincSol/golden-blood/actions/workflows/desktop.yml) [![Web CI](https://img.shields.io/github/actions/workflow/status/SincSol/golden-blood/web.yml?style=flat-square&labelColor=272115&branch=main&event=push&label=Web+CI)](https://github.com/SincSol/golden-blood/actions/workflows/web.yml) [![Mobile builds](https://img.shields.io/github/actions/workflow/status/SincSol/golden-blood/mobile.yml?style=flat-square&labelColor=272115&branch=main&event=push&label=Mobile+builds)](https://github.com/SincSol/golden-blood/actions/workflows/mobile.yml) [![UI boundary](https://img.shields.io/github/actions/workflow/status/SincSol/golden-blood/boundaries.yml?style=flat-square&labelColor=272115&branch=main&event=push&label=UI+boundary)](https://github.com/SincSol/golden-blood/actions/workflows/boundaries.yml)

<sub>[Static header / no animation](docs/assets/golden-blood-hero.png)</sub>

</div>

> [!IMPORTANT]
> **Golden Blood is in the foundations stage.** There is no installable framework or `golden` CLI yet. The capabilities, adapters, platform coverage and performance budgets below describe the proposed system, not shipped features or benchmark results. Follow the [planning review](https://github.com/SincSol/golden-blood/pull/1) and [live milestones](https://github.com/SincSol/golden-blood/milestones) for progress.

**Available today:** a pinned toolchain fixture, [toolchain verification](bench/toolchain/README.md), [standalone UI-host probes](bench/hosts/README.md) and [bare-compiler edit measurements](bench/edit/README.md). These are foundation investigations with documented limitations, not a working Golden Blood runtime or proof of cross-platform support.

## Why Golden Blood?

A window is the beginning of an app. Shipping it means solving storage, permissions, background work, platform lifecycles, packaging and updates. Changing the UI library should not require rebuilding all of those pieces.

Golden Blood is being designed to provide that application foundation in Blood. Your chosen UI library owns the interface. Golden Blood connects it to typed services, explicit permissions and a repeatable development and delivery workflow.

- **Choose the interface you want.** Connect one UI host through a versioned adapter; keep business logic independent of its widgets and rendering model.
- **Share the logic that matters.** Keep app state, business rules and tests in reusable Blood packages across desktop, web and phones.
- **Pay for the services you select.** Compose explicit plugins and initialize optional work when it is needed.
- **Make access explainable.** Scope permissions, handle cancellation and revocation, and return clear reasons when an operation is unavailable.
- **Keep the feedback loop short.** Check a small change, run tests without a window and get actionable diagnostics for people and coding agents.
- **Ship with a recovery path.** Plan packaging, signing, updates and rollback alongside the application itself.

These goals come from the [product requirements](https://github.com/SincSol/golden-blood/blob/planning/v1/PRD.md). Safety and correctness come first, followed by developer iteration, device resource use and application latency—in that order.

## How it fits together

<p align="center">
  <img src="docs/assets/architecture.png" alt="Proposed architecture: shared app logic and app presentation sit above Golden Blood and the chosen UI host. The host adapter connects to Golden's lifecycle, permissions and services. Selected providers connect to OS or browser facilities. Core and service packages have no UI dependency." width="1200">
</p>

**Your application** owns state, business rules, presentation and dependency selection. A notes app could keep editing and sync rules in a shared package while accessing scoped storage through a service.

**Your UI library** owns widgets, layout, rendering and interaction. Golden Blood does not introduce its own widget toolkit, renderer or mandatory app theme.

**The adapter** connects the host's event loop and lifecycle to Golden Blood. It translates service results, declares platform requirements and respects the host's ownership of native callbacks.

**Golden Blood** is planned to provide configuration, lifecycle coordination, permissions, typed service contracts, selected plugins and developer tools. Native bridges connect providers to the OS or browser.

A host change can require a new presentation layer, adapter, configuration and build recipe. The goal is to leave the **shared business-logic package unchanged**, not to make unrelated UI APIs interchangeable.

### UI library freedom

The plan starts with [Blood's first-party UI](https://github.com/anomalyco/blood/tree/dev/pkg/ui) and [zrowui](https://github.com/StringNick/zrowui), then evaluates [RaktUI](https://github.com/rbaljinder/RaktUI) against the same adapter contract. A system-webview adapter is an optional desktop direction. BloodUI remains under evaluation and is blocked on license clearance in the current plan.

Every adapter is **planned and unverified in Golden Blood** until its conformance checks pass. A library's upstream platform coverage does not automatically establish Golden Blood support. See the [adapter research](https://github.com/SincSol/golden-blood/blob/planning/v1/docs/research/UI_LIBRARIES.md).

## Six target families. Explicit support.

**macOS · Windows · Linux · Web · iOS · Android**

All six are development targets. None is advertised here as a verified Golden Blood release target.

- **Desktop:** application lifecycle, native integrations, installation and recoverable updates. Windows remains experimental until real-host checks pass; Linux coverage must name the tested distribution and display environment.
- **Web:** a browser-specific recipe, Wasm integration, scoped storage and offline behavior within browser permissions.
- **Mobile:** scene or activity lifecycle, suspension, restoration, system permissions and platform-store delivery.

A support claim must name the tested **compiler + SDK + adapter + plugins + architecture + OS** combination. It needs evidence for launch, input, lifecycle, permissions, packaging and relevant recovery behavior. A simulator or successful compile alone is not enough.

Services will differ by platform. The planned web backend does not promise native secret storage or SQLite; direct self-updates are desktop-only. Unsupported operations must return a typed reason. The [service matrix](https://github.com/SincSol/golden-blood/blob/planning/v1/ARCHITECTURE.md#service-matrix) records the proposed boundaries.

## Planned capabilities

### Application lifecycle

Configuration, host attachment, window identities, lifecycle events, background requests and deterministic cancellation. One owner per native event loop or callback; bounded work queues; no framework polling loop at idle.

### Storage and connectivity

Scoped files and application paths, preferences, SQLite migrations on eligible native targets, HTTP, WebSocket and transfers. The first private application MVP is a notes flow that can persist, sync and recover from interrupted work.

### Desktop integration

Menus, dialogs, clipboard, drag and drop, tray integration, shortcuts, deep links, single-instance behavior and file associations. Availability will be checked per host and platform rather than inferred from a shared API name.

### Mobile and browser integration

Lifecycle-aware work, permission changes, safe areas, keyboard and back behavior. The phone roadmap includes notifications, camera and photo access, sharing and biometric authorization; the browser roadmap includes history and offline-cache behavior within browser authority.

### Permissions and plugins

Typed, explicitly selected providers with scoped grants. Check permission before work, account for revocation before delivering sensitive results, and make denied calls diagnosable without exposing private data. Test doubles should let app logic run without devices or privileged services.

This is a proposed policy boundary for Golden-mediated calls, **not a sandbox for arbitrary native code linked into an app**.

### Developer tools and delivery

A planned `golden` CLI for setup, checks, development, diagnostics, builds and bundling; machine-readable output; deterministic tests; and restart or reload behavior based on what has actually been verified. Delivery work covers desktop installers and signed updates, static web bundles, and iOS/Android store workflows.

See the [architecture proposal](https://github.com/SincSol/golden-blood/blob/planning/v1/ARCHITECTURE.md) for contracts, ownership and platform boundaries.

## Performance is a budget, not a slogan

The framework should add as little work as possible to the UI host and application you already chose. The plan measures the **same workload with and without Golden Blood**, with fixed toolchains, raw results and reproducible runs.

**Proposed warm development targets**

- Check: **≤ 0.5 s**; headless tests: **≤ 3 s**.
- Visual reload: **≤ 3 s**; development build: **≤ 5 s**.
- Added check cost: **≤ 0.1 s**; added development rebuild cost: **≤ 10%**.

**Proposed framework-overhead targets**

- **Zero attributable idle wake-ups** and **0% attributable idle CPU** over the specified ten-minute observation.
- **≤ 5 MB** additional memory, with no retained growth over an eight-hour soak.
- **≤ 2 MB** additional stripped binary size without plugins.
- **≤ 20 ms** added time to first frame.
- **≤ 10 μs** framework time per service call, excluding OS work.
- **Zero attributable missed frames** in the standard scenes.

These are **unverified engineering goals**, not current measurements, universal guarantees or claims of being faster than Tauri, Electron or Flutter. Memory and size use decimal MB. Selected UI libraries, plugins, native dependencies and optional webview processes have their own costs and must be included in app-level reports.

The [measurement protocol](https://github.com/SincSol/golden-blood/blob/planning/v1/docs/research/PERFORMANCE_BASELINE.md) defines the paired runs, warm p95 checks, cold controls and evidence required before making performance claims.

## Roadmap

The live [GitHub milestones](https://github.com/SincSol/golden-blood/milestones) are the progress tracker. This is the intended sequence and required evidence, not a release calendar.

1. **[M0 · Foundations and decisions](https://github.com/SincSol/golden-blood/milestone/1)** — Validate toolchains and trust boundaries, record baseline costs, and review eleven architecture decisions. Exit: six CI lanes and accepted decisions.
2. **[M1 · Walking skeleton on six platforms](https://github.com/SincSol/golden-blood/milestone/2)** — Run a shared counter through Blood UI. Exit: launch, input, suspend/hide, resume and close on each target, with measured framework overhead.
3. **[M2 · UI library freedom](https://github.com/SincSol/golden-blood/milestone/3)** — Prove a shared contract across independent UI hosts. Exit: three adapters pass conformance on their declared targets and CI rejects regressions.
4. **[M3 · Config, permissions and plugin core](https://github.com/SincSol/golden-blood/milestone/4)** — Make service calls attributable and revocable. Exit: desktop and phone samples explain denied calls in redacted audit output.
5. **[M4 · Core services](https://github.com/SincSol/golden-blood/milestone/5)** — Deliver the first private app MVP: notes with scoped storage and sync. Exit: persistence, sync, restoration and offline checks across six targets.
6. **[M5 · Desktop integration](https://github.com/SincSol/golden-blood/milestone/6)** — Share OS integrations across hosts. Exit: two adapters pass one checklist on three desktop systems, including explicit unsupported paths.
7. **[M6 · Phone and web integration](https://github.com/SincSol/golden-blood/milestone/7)** — Respect device lifetimes and browser permissions. Exit: platform checklists pass cancellation and revocation cases.
8. **[M7 · Developer experience](https://github.com/SincSol/golden-blood/milestone/8)** — Reduce setup work and diagnose slow edits. Exit: newcomers create, debug and test from the docs, with measured agent wait times.
9. **[M8 · Packaging, signing and updates](https://github.com/SincSol/golden-blood/milestone/9)** — Produce recoverable artifacts with provenance. Exit: desktop install/update/rollback, web deployment and approved mobile test distribution.
10. **[M9 · Quality hardening](https://github.com/SincSol/golden-blood/milestone/10)** — Verify resource budgets and release safety on reference devices. Exit: required evidence, approved documented performance exceptions where applicable, and no unresolved safety failures.
11. **[M10 · Documentation, beta and release](https://github.com/SincSol/golden-blood/milestone/11)** — Make supported configurations reproducible by others. Exit: external beta developers ship apps and the release checklist passes for the declared maturity.

The planning horizon called “v1” is not a stable-release promise. The [release criteria](https://github.com/SincSol/golden-blood/blob/planning/v1/PRD.md#release-meaning) also depend on demonstrated upstream Blood compatibility.

## Get involved

**Start with the foundations.** Useful early contributions are reproducible measurements, host-integration probes, platform evidence and reviews of proposed contracts.

- [Measure edit and rebuild costs · #2](https://github.com/SincSol/golden-blood/issues/2)
- [Measure bare UI hosts · #3](https://github.com/SincSol/golden-blood/issues/3)
- [Pin and verify the toolchain · #4](https://github.com/SincSol/golden-blood/issues/4)
- [Follow the foundations epic · #5](https://github.com/SincSol/golden-blood/issues/5)

Read the relevant issue and its acceptance criteria before starting. In a report or pull request, include the compiler version, UI library revision, OS, CPU architecture, reproduction steps and observed result. State what could not be tested. Keep credentials, private paths and personal data out of public reports.

You can clone the repository to review its current state:

```sh
git clone https://github.com/SincSol/golden-blood.git
cd golden-blood
```

This checkout contains documentation and foundation probes, not an app quickstart. To reproduce an investigation, follow its linked README and pinned prerequisites. Framework installation instructions and app examples will arrive with verified implementation. The proposed `golden` commands are not available yet.

<details>
<summary><strong>Planning documents and design decisions</strong></summary>

The proposal is maintained on the `planning/v1` branch and reviewed in [PR #1](https://github.com/SincSol/golden-blood/pull/1).

- [Product requirements](https://github.com/SincSol/golden-blood/blob/planning/v1/PRD.md) — users, scope, acceptance and release criteria.
- [Architecture](https://github.com/SincSol/golden-blood/blob/planning/v1/ARCHITECTURE.md) — adapters, service contracts, permissions and delivery.
- [Implementation plan](https://github.com/SincSol/golden-blood/blob/planning/v1/IMPLEMENTATION_PLAN.md) — tasks, dependencies and exit demonstrations.
- [Architecture decisions](https://github.com/SincSol/golden-blood/tree/planning/v1/docs/adr) — eleven proposals under review.
- [UI library research](https://github.com/SincSol/golden-blood/blob/planning/v1/docs/research/UI_LIBRARIES.md) — candidate hosts and evidence gaps.
- [Performance protocol](https://github.com/SincSol/golden-blood/blob/planning/v1/docs/research/PERFORMANCE_BASELINE.md) — how overhead and feedback loops will be measured.
- [Framework parity research](https://github.com/SincSol/golden-blood/blob/planning/v1/docs/research/FRAMEWORK_PARITY.md) — proposed integration and migration coverage.
- [Contributor workflow proposal](https://github.com/SincSol/golden-blood/blob/planning/v1/AGENTS.md) — scoped work, evidence and verification.

</details>

## Scope and license

Golden Blood is intended to be open source. **MIT is proposed, pending maintainer approval; no license has been adopted on `main` yet.** This README does not grant an MIT license. License selection remains part of the planning review.

The current scope excludes a new UI toolkit, mixed UI hosts within one app, runtime-loaded plugins, a visual builder, hosted cloud services and a marketplace. The focus is the application foundation around the UI library you choose.

Golden Blood is a [SincSol](https://github.com/SincSol) project built for the [Blood ecosystem](https://github.com/anomalyco/blood), independently of Anomaly.

---

<div align="center">

<img src="docs/assets/golden-mark.svg" alt="Golden Blood droplet mark" width="40">

**Your UI. Our foundation.**<br>
<sub>Built for Blood. Designed to earn its performance claims.</sub>

[Follow the roadmap](https://github.com/SincSol/golden-blood/milestones) · [Explore the issues](https://github.com/SincSol/golden-blood/issues)

</div>
