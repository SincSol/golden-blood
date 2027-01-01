# Contributor rules
Golden Blood is not a UI library. No widgets, layout, rendering, text drawing, app themes or design system.<br>
Keep core and plugins independent of every UI library.<br>
Check after every edit and test without a window.<br>
Protect safety first, then iteration, idle cost and response time in that order.<br>
Work on one issue per branch and pull request.

## Read only what you need

Start from the issue ID in IMPLEMENTATION_PLAN.md. PRD.md owns outcomes, ARCHITECTURE.md owns contracts and accepted docs/adr decisions govern their design. Explicit owner instructions take precedence. For conflicting project rules prefer this file for workflow, then accepted ADRs, PRD, architecture and plan. Stop and ask about conflicts before changing behavior. Proposed decisions are hypotheses.

Future map — pkg/golden for lifecycle and service ports, perm for scopes, native for ABI, plugin/<name> for providers, testing for fakes, update for recovery. adapters/contract owns conformance. apps/golden-cli owns commands. templates and examples exercise integrations. bench stores paired measurements. Read adjacent tests first. Keep files small and single-purpose.

## Loop

Commands below describe the intended workflow. Golden commands await implementation. Blood commands are [source checked](docs/research/BLOOD_CAPABILITIES.md), local help UNVERIFIED. M0-03 must record `blood --help`, verify the pinned CLI and correct differences before use. FILE is a changed source or its test file.

Step | Command | When | Warm limit
---|---|---|---
Check | `blood check FILE` | Every edit | 0.5 s
Headless | `blood test FILE` | Logical change with fakes | 3 s
See | `golden dev` | Visible changes only | 3 s reload
Build | `golden build --dev` | Finish affected implementation | 5 s
Release | CI only | Release validation | Track

No full build for ordinary edits, documentation or data-only review. Never require a local release build. Before finishing implementation run `blood check FILE`, `blood lint FILE`, `blood test FILE` and repeat for affected paths. Run `blood test adapters/contract` for any adapter or port change once available, plus its real-host cases. Require a development build per affected target locally or in target CI. Until the CLI exists use `blood build --dev ENTRY` on the target runner. Record unavailable checks and missing hardware.

Use an isolated Git worktree per task. Preserve warm checkout stores. Limit BLOOD_JOBS to a share of available cores. Never share a mutable checkout or flush other agents’ caches.

## Review gates

- Does the patch preserve ≤0.1 s added check and ≤10% added dev rebuild, even with 50 packages? Are interfaces narrow, imports selected and native archives verified? No umbrella, generated source, build scripts, native compilation or release tuning in the edit loop.
- Does idle work drop to zero CPU and wakes for ten minutes? Are queues, logs and caches bounded, large data streamed, leases retired and background work paused? No polling, heartbeat, unbounded storage or threads outside the shared pool. Require ≤5 MB extra memory, no eight-hour growth and ≤2 MB extra stripped size without plugins.
- Is optional work deferred until first frame? No main-thread blocking. Use typed events, move buffers and test cancellation. Require ≤20 ms startup tax, ≤10 microseconds dispatch and delivery excluding OS cost and zero attributable frame misses. Check counters and [methods](docs/research/PERFORMANCE_BASELINE.md).

## Dependencies and conduct

Start with std. First-party candidates by purpose are toml and jsonschema for configuration, http for transport subject to backend review, crypto.awslc and tls.awslc only after production review, bsqlite and sql for storage, objc and jni for bridges, watch for changes, log and otel for diagnostics, zip for packaging and verify for models. Confirm with `blood pkg search`, `blood map` and `blood show` on the pin. Each new dependency requires an accepted ADR or approved issue.

UI imports belong only in adapters/, templates/ and examples/. Never vendor or patch a UI library without an ADR. Never reuse unlicensed code, use *.Unaudited crypto or TLS outside isolated tests, commit secrets, silently substitute platforms, relax budgets to pass CI, disable tests or lints, refactor unrelated code, force-push, or publish or sign without a human.

Follow `blood guide naming` and `blood guide style`. Return typed errors with stable code, redacted cause, concrete fix and help link. Say what failed in plain words. Avoid blame and private paths. Offer noninteractive JSON and meaningful exit codes.

## Done

Include tests, documentation, a working example, budget evidence and changelog entry for behavior changes. Record impact for each platform and adapter, including explicit unsupported cases. Use `type(scope) short imperative summary [ID]` for commits. Never mark unrun checks as passes.

## Open questions

Ask before changing public APIs, contracts, permissions, dependencies or security-sensitive behavior. Ask when a platform cannot support a feature or documents disagree.
