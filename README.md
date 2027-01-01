# Golden Blood

Golden Blood is an application framework in development for [Blood](https://blood-lang.org/). Its goal is to let you ship one Blood codebase to **macOS, Windows, Linux, Web, iOS and Android** using the UI library you choose.

**Status — Foundations.** We’re testing the compiler, measuring build costs and checking how different UI libraries run their event loops. There is no installable framework or `golden` CLI yet. The six platforms are targets for development.

[Planning PR](https://github.com/SincSol/golden-blood/pull/1) · [First milestone](https://github.com/SincSol/golden-blood/milestone/1) · [Roadmap](https://github.com/SincSol/golden-blood/milestones)

## Where Golden Blood fits

Golden Blood is not a UI library. Your UI library draws the interface and handles input. Golden Blood will provide the services and tools around it.

| Layer | Responsibility |
| --- | --- |
| Your shared Blood packages | App state, business rules and tests that run without a window |
| Your UI library | Windows, layout, rendering, accessibility and interaction |
| The adapter | Connect the host event loop, translate service results and declare platform requirements |
| Golden Blood | App configuration, lifecycle, scoped permissions, plugins, native services, build tools, signing and updates |

For example, a notes app could keep editing and sync rules in a shared package. A file service would save notes within an allowed folder. Switching UI libraries would change the presentation and adapter while leaving the editing and sync rules intact.

We plan to test [Blood’s first-party UI](https://github.com/anomalyco/blood/tree/v0.0.30/pkg/ui) and [zrowui](https://github.com/StringNick/zrowui) before freezing the adapter contract, then evaluate [RaktUI](https://github.com/rbaljinder/RaktUI). Each adapter will declare which targets it can support.

## What we measure

Safety and correctness come first. We then prioritize three things, in order.

1. **Short feedback loops for developers and coding agents.** Aim for warm checks within 0.5 seconds and window-free tests within 3 seconds. Measure the extra cost against the same app without Golden Blood.
2. **Low device use.** Aim for zero framework-caused wake-ups at idle and at most 5 MB of extra memory.
3. **Responsive apps.** Aim to add at most 20 milliseconds before the first frame and 10 microseconds per service call, excluding the system’s own work.

These are engineering targets. The [baseline protocol](https://github.com/SincSol/golden-blood/blob/planning/v1/docs/research/PERFORMANCE_BASELINE.md) explains how we’ll test them.

## Follow development

Start with the [foundations epic](https://github.com/SincSol/golden-blood/issues/5). The first investigations cover [edit and rebuild times](https://github.com/SincSol/golden-blood/issues/2), [standalone UI costs](https://github.com/SincSol/golden-blood/issues/3) and [compiler compatibility](https://github.com/SincSol/golden-blood/issues/4).

The [product requirements](https://github.com/SincSol/golden-blood/blob/planning/v1/PRD.md), [architecture](https://github.com/SincSol/golden-blood/blob/planning/v1/ARCHITECTURE.md) and [implementation plan](https://github.com/SincSol/golden-blood/blob/planning/v1/IMPLEMENTATION_PLAN.md) are under review. If you’re evaluating a target, include your Blood version, UI library, operating system and CPU architecture in any [issue report](https://github.com/SincSol/golden-blood/issues). Leave out credentials and private data.
