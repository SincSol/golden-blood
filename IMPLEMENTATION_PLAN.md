# Implementation plan
Start with M0-01 and keep failed measurements visible.<br>
Each numbered item is one pull request with a matching backlog ID.<br>
Epics collect evidence and close a phase only after its demo passes.<br>
Use the [backlog](tools/planning/backlog.json) for full acceptance and dependencies.<br>
This checklist describes future work. Signing and publication require human approval.

## How to ask for one phase

> Read AGENTS.md and IMPLEMENTATION_PLAN.md. Work only within phase M1. Check its prerequisite receipts, take one unblocked task per branch and stop at its exit demo. Do not sign, publish or merge.

> Read AGENTS.md, then do only task M1-03 from IMPLEMENTATION_PLAN.md. Stop when its acceptance criteria pass.

S changes one narrow artifact or fixture. M changes one behavior and its adjacent tests. L is a bounded integration or investigation with one acceptance trace. Split before coding if it needs multiple independent reviews. Folder names are starting points. For an unbuilt path read the linked architecture and adjacent package first. F numbers refer to the [PRD](PRD.md#mvp-scope). Each task also names an ADR in its issue body. Sizes express scope only.

## Dependencies and parallel work

M0 → M1 → M2 → M3 → M4. After M3 start independent M7 tooling. M5 and M6 can proceed together after M4. M7 tray and cross-device starters wait for their named providers. M5, M6 and M7 join at M8 → M9 → M10. Within a phase use separate worktrees for independent platform receipts. An epic dependency requires the whole exit demo. Each task’s dependency list gives direct blockers, with the phase prerequisites always applying. Do not count a skipped device as passing.

## M0 Foundations and decisions

Establish the compiler, evidence and trust boundaries. Prerequisites — none. Tracking epic M0-E.

- [ ] **M0-01** Measure edit invalidation first (L, F09). Read `docs/research/PERFORMANCE_BASELINE.md and bench/results`. Needs no prior task. Publish raw check, test, dev build and reload rows with cold controls and reproducibility notes.
- [ ] **M0-02** Measure bare UI hosts (L, F11). Read `bench/hosts`. Needs no prior task. Separate build, interaction, first frame, idle CPU, memory and bytes for all 24 cells with explicit blocks.
- [ ] **M0-03** Pin the workspace and verify compiler help (M, F09). Read `workspace.blood`. Needs no prior task. Reopen a clean lock, capture version and help, verify every agent command and compare compiler modes.
- [ ] **M0-04** Check desktop workspace jobs (M, F02). Read `.github/workflows/desktop.yml`. Needs M0-03. A broken member fails every job and a second clean run reuses its store.
- [ ] **M0-05** Check the Wasm toolchain (S, F02). Read `.github/workflows/web.yml`. Needs M0-03. Link a fixture and surface an actionable missing linker error.
- [ ] **M0-06** Check mobile cross builds (M, F02). Read `.github/workflows/mobile.yml`. Needs M0-03. Inspect both arm64 outputs and fail on a wrong SDK floor.
- [ ] **M0-07** Define contribution and private disclosure rules (S, F12). Read `CONTRIBUTING.md`. Needs no prior task. Preview both forms and route a mock private report away from public issues.
- [ ] **M0-08** Probe Blood ui loop attachment (L, F01). Read `bench/hosts/blood_ui`. Needs M0-03. Wake from a worker during close on three hosts with no stale delivery.
- [ ] **M0-09** Probe zrowui attachment and overlap (L, F01). Read `bench/hosts/zrowui`. Needs M0-03. Show one delivered result, one tray provider and no wake after teardown on each desktop.
- [ ] **M0-10** Trace iOS scene ownership (L, F02). Read `bench/hosts/ios`. Needs M0-03. Recreate a scene and count one completion per delivered event in both shells.
- [ ] **M0-11** Trace Android bootstrap ownership (L, F02). Read `bench/hosts/android`. Needs M0-03. Prove one bootstrap, one back response and no callbacks into the old Activity.
- [ ] **M0-12** Verify the grant closure (L, F04). Read `bench/grants`. Needs M0-03. Remove each grant in turn and record check errors plus the caller-supplied service boundary.
- [ ] **M0-13** Classify safe reload edits (L, F09). Read `bench/reload`. Needs M0-02, M0-03, M0-08, M0-09. Publish a per-host restart table including stale callback and counter preservation results.
- [ ] **M0-14** Evaluate Zroship and update trust (L, F10). Read `docs/research/FRAMEWORK_PARITY.md`. Needs no prior task. Record format-by-format adoption or fallback and a rejected tampered artifact using test identities only.
- [ ] **M0-15** Bound the webview bridge (L, F15). Read `docs/research/bridge.md`. Needs no prior task. Trace rejected remote, oversized and revoked messages before native dispatch.
- [ ] **M0-16** Validate prebuilt native archives (L, F09). Read `bench/archives`. Needs M0-03. Show no native compilation in a warm consumer trace and reject a changed digest.
- [ ] **M0-17** Reject transitive UI imports (S, F03). Read `.github/workflows/boundaries.yml`. Needs M0-03. Fail seeded direct and indirect UI edges and allow an isolated adapter.
- [ ] **M0-18** Instrument paired agent timings (M, F09). Read `bench/loop`. Needs M0-01. Replay a fixed timing trace and verify nearest-rank p95, zero handling and paired overhead.
- [ ] **M0-19** Review pins and ratify decisions (S, F12). Read `docs/adr`. Needs M0-04, M0-05, M0-06, M0-07, M0-08, M0-09, M0-10, M0-11, M0-12, M0-13, M0-14, M0-15, M0-16, M0-17, M0-18. Trace each accepted ADR to a result or keep the milestone blocked.

**Exit** — Empty workspace CI passes on six lanes, baselines are recorded for eligible hosts and all eleven ADRs are accepted.

**Demo** — Replay a leaf edit, inspect receipts and reject a forbidden UI edge.

## M1 Walking skeleton on six platforms

Run one shared counter through Blood ui. Prerequisites — M0. Tracking epic M1-E.

- [ ] **M1-01** Define the application lifecycle (M, F02). Read `pkg/golden/lifecycle.blood`. Needs M0-E. Replay duplicate resume and close without invoking callbacks twice.
- [ ] **M1-02** Specify the host port (M, F02). Read `adapters/contract/port.blood`. Needs M1-01. Reject a stale window token and detach once after cancellation.
- [ ] **M1-03** Drive a headless counter (M, F02). Read `examples/counter/logic`. Needs M1-02. Replay the same trace twice with identical state and no host access.
- [ ] **M1-04** Attach the macOS counter (M, F02). Read `adapters/blood_ui/macos`. Needs M1-03. Open and hide twice, increment and quit with one main menu.
- [ ] **M1-05** Attach the Windows counter (M, F02). Read `adapters/blood_ui/windows`. Needs M1-03. Close during a queued completion and observe no second dispatch.
- [ ] **M1-06** Attach the Linux counter (M, F02). Read `adapters/blood_ui/linux`. Needs M1-03. Increment after idle and diagnose a missing wgpu library before opening.
- [ ] **M1-07** Attach the iOS counter (M, F02). Read `adapters/blood_ui/ios`. Needs M1-03. Background and restore with the count intact and no old view lease.
- [ ] **M1-08** Attach the browser counter (M, F02). Read `adapters/blood_ui/web`. Needs M1-03. Hide, restore and reload with one active listener per event.
- [ ] **M1-09** Attach the Android counter (M, F02). Read `adapters/blood_ui/android`. Needs M1-03. Rotate, increment and exit with one live Activity generation.
- [ ] **M1-10** Report failures without losing state (M, F02). Read `pkg/golden/error.blood`. Needs M1-01. Force a startup failure and parse one redacted report with intact state.
- [ ] **M1-11** Scaffold a split app (M, F09). Read `apps/golden-cli/new`. Needs M1-03. Create twice in one path and refuse overwrite on the second invocation.
- [ ] **M1-12** Run a selected entry (M, F09). Read `apps/golden-cli/run`. Needs M1-11, M1-04. Start a fresh counter in at most three commands and return its exit code.
- [ ] **M1-13** Diagnose missing prerequisites (S, F09). Read `apps/golden-cli/doctor`. Needs M1-11. Remove each prerequisite and verify a stable JSON code and fix.
- [ ] **M1-14** Select checks from changed paths (M, F09). Read `apps/golden-cli/check`. Needs M1-11. Compare leaf, manifest and unknown paths to full-check results in JSON.
- [ ] **M1-15** Limit shared workers and mailboxes (M, F02). Read `pkg/golden/work`. Needs M1-01. Saturate the queue, verify Busy, cancellation, zero idle workers and bounded retained bytes.
- [ ] **M1-16** Publish the first framework tax (M, F02). Read `bench/results`. Needs M1-04, M1-05, M1-06, M1-07, M1-08, M1-09, M1-10, M1-12, M1-13, M1-14, M1-15. Publish p95 check and rebuild deltas, CPU, RSS, size and first frame with failures visible.

**Exit** — All six targets launch, increment, suspend or hide, resume and close with a paired tax report.

**Demo** — Increment offline on six targets and compare logic hashes.

## M2 UI library freedom

Prove that two independent loops and a third adapter can share one contract. Prerequisites — M1. Tracking epic M2-E.

- [ ] **M2-01** Exercise the adapter contract (L, F01). Read `adapters/contract/tests`. Needs M1-E. A deliberately stale lease and duplicate owner both fail the suite.
- [ ] **M2-02** Attach zrowui desktop windows (M, F03). Read `adapters/zrowui/desktop`. Needs M2-01. Increment and close after a queued completion on three desktop runners.
- [ ] **M2-03** Attach the zrowui browser host (M, F03). Read `adapters/zrowui/web`. Needs M2-01. Pass the browser trace including teardown and restore.
- [ ] **M2-04** Attach zrowui iOS scenes (M, F03). Read `adapters/zrowui/ios`. Needs M2-01. Discard a queued result after scene replacement and pass the live trace.
- [ ] **M2-05** Attach zrowui Android events (M, F03). Read `adapters/zrowui/android`. Needs M2-01. Pass recreation without a duplicate export or repeated callback.
- [ ] **M2-06** Isolate the RaktUI desktop root (M, F03). Read `adapters/raktui/desktop`. Needs M2-01. Show one ui identity, a clean logic diff and passing desktop traces.
- [ ] **M2-07** Attach RaktUI browser events (M, F03). Read `adapters/raktui/web`. Needs M2-06. Pass browser conformance with identical counter results.
- [ ] **M2-08** Validate adapter recipes (S, F01). Read `adapters/contract/manifest`. Needs M2-01. Reject an unknown schema and two conflicting bootstrap providers.
- [ ] **M2-09** Reject unreachable target selections (M, F01). Read `apps/golden-cli/targets`. Needs M2-08. Exercise all three entry points against one shared resolver fixture before compilation, then rerun the build CLI case in M8-01.
- [ ] **M2-10** Resolve duplicate service providers (M, F01). Read `adapters/contract/providers`. Needs M2-01. Request a duplicated tray provider and observe deterministic refusal.
- [ ] **M2-11** Publish tested compatibility tuples (M, F01). Read `docs/compatibility.md`. Needs M2-02, M2-03, M2-04, M2-05, M2-07, M2-08. Remove one receipt and verify the row loses official status.
- [ ] **M2-12** Gate check and development budgets (M, F01). Read `bench/loop`. Needs M1-E. Seed a 0.11 s check increase and an 11% rebuild increase and fail both.
- [ ] **M2-13** Gate runtime counters and idle cost (M, F01). Read `bench/runtime`. Needs M1-E. Seed one regression per metric and verify blocking output with trace links.
- [ ] **M2-14** Document an adapter submission (S, F01). Read `docs/adapters.md`. Needs M2-08, M2-10. Have a fresh reviewer classify a deliberately incomplete recipe.
- [ ] **M2-15** Record the BloodUI licence gate (S, F01). Read `docs/research/UI_LIBRARIES.md`. Needs M1-E. Verify the compatibility table and templates contain no enabled BloodUI path.
- [ ] **M2-16** Freeze contract version one (S, F03). Read `adapters/contract/README.md`. Needs M2-09, M2-10, M2-11, M2-12, M2-13, M2-14, M2-15. Replay three hosts with byte-identical logic and reject a future major version.

**Exit** — Three adapters pass conformance for declared targets and CI rejects regressions.

**Demo** — Swap all three hosts without a logic diff and request an unavailable phone target.

## M3 Config, permissions and plugin core

Make every service call attributable and revocable. Prerequisites — M2. Tracking epic M3-E.

- [ ] **M3-01** Validate application configuration (M, F04). Read `pkg/golden/config`. Needs M2-E. Reject unknown keys and duplicate IDs with source locations before startup.
- [ ] **M3-02** Model scoped capabilities (M, F04). Read `pkg/golden/perm/scope`. Needs M3-01. Run allow, revoke and ambiguous-normalization fixtures with no provider invoked on denial.
- [ ] **M3-03** Preview minimal Blood grants (M, F04). Read `apps/golden-cli/grants`. Needs M3-02. Compare direct, transitive and FFI diffs and prove check leaves files untouched.
- [ ] **M3-04** Broker phone permission requests (M, F04). Read `pkg/golden/perm/mobile`. Needs M3-02. Deny, revoke in settings and resume without a second action or prompt loop.
- [ ] **M3-05** Validate plugin manifests (M, F05). Read `pkg/golden/plugin/manifest`. Needs M3-01. Reject incompatible contracts, unknown scopes and unpinned native payloads.
- [ ] **M3-06** Keep unlisted plugins absent (M, F05). Read `apps/golden-cli/plugins`. Needs M3-03, M3-05. Show absent compile, link and start receipts for an unlisted fixture.
- [ ] **M3-07** Retire plugins after last use (M, F05). Read `pkg/golden/plugin/lifetime`. Needs M3-05. Race first use, cancel and teardown and show no idle workers or timers.
- [ ] **M3-08** Route typed service results (M, F05). Read `pkg/golden/service`. Needs M3-02, M3-07. Interleave results and cancellation and deliver exactly one terminal status per ID.
- [ ] **M3-09** Gate service dispatch overhead (M, F05). Read `bench/calls`. Needs M3-08. Fail an injected p95 above ten microseconds excluding system work.
- [ ] **M3-10** Bridge Apple callbacks (M, F05). Read `pkg/golden/native/apple`. Needs M3-08. Run lifecycle tests with repeated cancellation and zero outstanding tokens.
- [ ] **M3-11** Bridge Android callbacks (M, F05). Read `pkg/golden/native/android`. Needs M3-08. Repeat rotation under load and account for every global reference.
- [ ] **M3-12** Bridge C callbacks (M, F05). Read `pkg/golden/native/c`. Needs M3-08. Exercise zero-length, cancellation and invalid handles under a leak checker.
- [ ] **M3-13** Scaffold a sample plugin (M, F05). Read `templates/plugin`. Needs M3-04, M3-06, M3-10, M3-11, M3-12. Call through two hosts on desktop and phone and verify the same typed result.
- [ ] **M3-14** Explain effective permissions (S, F04). Read `apps/golden-cli/permissions`. Needs M3-03, M3-08. Compare JSON to a fixture with one missing and one revoked grant.
- [ ] **M3-15** Review the service threat model (M, F04). Read `docs/security.md`. Needs M3-13, M3-14. Record a mitigation, residual risk and failing test reference per boundary.
- [ ] **M3-16** Test denial before dispatch (M, F04). Read `pkg/golden/perm/tests`. Needs M3-15. Assert zero OS calls and exactly one redacted refusal per blocked request.

**Exit** — Two hosts on desktop and phone run the sample and explain a denied call in a redacted audit.

**Demo** — Remove a scope and show that the OS never receives the request.

## M4 Core services

Give a notes app scoped storage and sync. Prerequisites — M3. Tracking epic M4-E.

- [ ] **M4-01** Confine app paths and file streams (M, F06). Read `pkg/golden/plugin/fs`. Needs M3-E. Reject an escaping link and cancel a large read with no open handle.
- [ ] **M4-02** Persist bounded preferences (M, F06). Read `pkg/golden/plugin/store`. Needs M4-01. Simulate quota exhaustion and restore the last committed values.
- [ ] **M4-03** Migrate SQLite stores safely (L, F06). Read `pkg/golden/plugin/sql`. Needs M4-01. Fail the second migration and reopen unchanged data with the old version.
- [ ] **M4-04** Constrain HTTPS transport (M, F06). Read `pkg/golden/plugin/http`. Needs M3-E. Refuse an invalid certificate or off-scope redirect and document any browser limitation.
- [ ] **M4-05** Bound WebSocket sessions (M, F06). Read `pkg/golden/plugin/socket`. Needs M4-04. Flood a fake connection and verify bounded bytes and no idle retry timer.
- [ ] **M4-06** Resume scoped transfers (M, F06). Read `pkg/golden/plugin/transfer`. Needs M4-04. Interrupt at three offsets and reject a changed entity before appending.
- [ ] **M4-07** Store secret references (M, F06). Read `pkg/golden/plugin/secret`. Needs M3-E. Lock the provider and verify explicit failure and no plaintext in exports.
- [ ] **M4-08** Gate clipboard access (M, F06). Read `pkg/golden/plugin/clipboard`. Needs M3-E. Deny background reads and round-trip Unicode on an allowed gesture.
- [ ] **M4-09** Validate open requests (M, F06). Read `pkg/golden/plugin/opener`. Needs M4-01. Reject disallowed schemes and revoked files before opening.
- [ ] **M4-10** Report coarse system capabilities (S, F06). Read `pkg/golden/plugin/system`. Needs M3-E. Compare fake and real capability shapes and reject unavailable calls.
- [ ] **M4-11** Cancel work on suspension (M, F06). Read `pkg/golden/work/suspend`. Needs M4-06. Hide during upload and verify zero retries before resume.
- [ ] **M4-12** Trim on resource pressure (M, F06). Read `pkg/golden/work/pressure`. Needs M4-11. Replay a burst and verify cache shrinkage and deferred optional downloads.
- [ ] **M4-13** Restore versioned app state (M, F06). Read `pkg/golden/state`. Needs M4-02. Interrupt a write and restore the last valid schema without partial state.
- [ ] **M4-14** Export bounded diagnostic logs (M, F06). Read `pkg/golden/plugin/log`. Needs M3-E. Overflow the ring and verify export limits and absence of planted secrets.
- [ ] **M4-15** Certify service fakes (M, F06). Read `pkg/golden/testing`. Needs M4-03, M4-05, M4-07, M4-08, M4-09, M4-10, M4-12, M4-13, M4-14. Disconnect all external access and pass every core service scenario.
- [ ] **M4-16** Exercise notes recovery end to end (L, F06). Read `examples/notes/logic`. Needs M4-15. Edit offline, interrupt sync, reopen and reconcile on six targets with identical headless results.

**Exit** — One notes flow persists, syncs and restores across six targets and passes offline tests.

**Demo** — Interrupt sync then reopen the last committed note on each target.

## M5 Desktop integration

Share desktop OS actions across hosts. Prerequisites — M4. Tracking epic M5-E.

- [ ] **M5-01** Route native menu actions (M, F07). Read `pkg/golden/plugin`. Needs M4-E. Reopen twice and count one action.
- [ ] **M5-02** Manage a single tray lease (M, F07). Read `pkg/golden/plugin`. Needs M4-E. Quit and confirm the icon and callbacks disappear.
- [ ] **M5-03** Open native file panels (M, F07). Read `pkg/golden/plugin`. Needs M4-E. Cancel without granting access.
- [ ] **M5-04** Deliver desktop notifications (M, F07). Read `pkg/golden/plugin`. Needs M4-E. Activate once after resume and deduplicate replay.
- [ ] **M5-05** Transfer drag payloads (M, F07). Read `adapters/contract`. Needs M4-E. Refuse an oversized drop before reading bytes.
- [ ] **M5-06** Register global shortcuts (M, F07). Read `pkg/golden/plugin`. Needs M4-E. Claim a taken key and verify a typed conflict.
- [ ] **M5-07** Route second launches (M, F07). Read `pkg/golden`. Needs M4-E. Launch twice concurrently and record one owner.
- [ ] **M5-08** Manage login opt-in (M, F07). Read `pkg/golden/plugin`. Needs M4-E. Toggle twice and inspect the OS login list.
- [ ] **M5-09** Restore desktop geometry (M, F07). Read `adapters/contract`. Needs M4-E. Remove a monitor and recover a reachable window.
- [ ] **M5-10** Dispatch desktop links (M, F07). Read `pkg/golden`. Needs M4-E. Replay the same delivery and see one action.
- [ ] **M5-11** Register document associations (M, F07). Read `apps/golden-cli/bundle`. Needs M4-E. Open a fixture and reject an unrelated extension.
- [ ] **M5-12** Limit bundled helpers (M, F07). Read `pkg/golden/plugin`. Needs M4-E. Reject a changed helper and kill an over-time fixture.
- [ ] **M5-13** Publish OS progress (M, F07). Read `pkg/golden/plugin`. Needs M4-E. Clear on completion or report unsupported.
- [ ] **M5-14** Check display server limits (M, F07). Read `bench`. Needs M4-E. Compare three denied global operations with capability reports.
- [ ] **M5-15** Isolate the desktop webview (L, F15). Read `adapters/contract`. Needs M4-E. Reject remote navigation and denied messages before dispatch.
- [ ] **M5-16** Replay the utility checklist (M, F07). Read `bench`. Needs M5-01, M5-02, M5-03, M5-04, M5-05, M5-06, M5-07, M5-08, M5-09, M5-10, M5-11, M5-12, M5-13, M5-14, M5-15. Publish six passing host and OS receipts with gaps marked.

**Exit** — Two adapters pass one checklist on three desktop systems including explicit unsupported paths.

**Demo** — Open a second instance, route a file and quit from the tray where available.

## M6 Phone and web integration

Respect device lifetimes and browser authority. Prerequisites — M4. Tracking epic M6-E.

- [ ] **M6-01** Respect phone suspension (M, F08). Read `pkg/golden`. Needs M4-E. Trace no work after expiry.
- [ ] **M6-02** Forward surface changes (M, F08). Read `adapters/contract`. Needs M4-E. Rotate during input and count one back reply.
- [ ] **M6-03** Request discrete haptics (M, F08). Read `pkg/golden/plugin`. Needs M4-E. Suspend and verify no late vibration.
- [ ] **M6-04** Authorize a local action (M, F08). Read `pkg/golden/plugin`. Needs M4-E. Cancel and reject replay of that result.
- [ ] **M6-05** Lease camera access (M, F08). Read `pkg/golden/plugin`. Needs M4-E. Background during capture and observe a closed session.
- [ ] **M6-06** Select a photo privately (M, F08). Read `pkg/golden/plugin`. Needs M4-E. Cancel and verify no library-wide grant.
- [ ] **M6-07** Scan one barcode (M, F08). Read `pkg/golden/plugin`. Needs M6-05. Read a known fixture once and discard the frame.
- [ ] **M6-08** Share a temporary file (M, F08). Read `pkg/golden/plugin`. Needs M4-E. Dismiss and verify deletion.
- [ ] **M6-09** Request a location fix (M, F08). Read `pkg/golden/plugin`. Needs M4-E. Revoke mid-request and discard coordinates.
- [ ] **M6-10** Schedule local notices (M, F08). Read `pkg/golden/plugin`. Needs M4-E. Replace a scheduled notice without duplicates.
- [ ] **M6-11** Handle push registration (M, F08). Read `pkg/golden/plugin`. Needs M6-10. Invalidate the token and ignore stale deliveries.
- [ ] **M6-12** Verify associated links (M, F08). Read `pkg/golden`. Needs M4-E. Reject a mismatched domain on cold launch.
- [ ] **M6-13** Map browser capabilities (M, F08). Read `pkg/golden/plugin`. Needs M4-E. Run allow and deny cases in three engines.
- [ ] **M6-14** Integrate browser history (M, F08). Read `adapters/contract`. Needs M4-E. Back and forward restore one state each.
- [ ] **M6-15** Cache an offline web release (M, F08). Read `apps/golden-cli/bundle`. Needs M6-13. Disconnect during replacement and load a complete prior bundle.
- [ ] **M6-16** Replay phone and browser flows (M, F08). Read `bench`. Needs M6-01, M6-02, M6-03, M6-04, M6-05, M6-06, M6-07, M6-08, M6-09, M6-10, M6-11, M6-12, M6-13, M6-14, M6-15. Publish physical phone and browser receipts including denied cases.

**Exit** — Phone and browser checklists pass with cancellation and revocation.

**Demo** — Revoke camera during a scan and navigate back offline.

## M7 Developer experience

Remove manual setup and diagnose slow edits. Prerequisites — M3. Tracking epic M7-E.

- [ ] **M7-01** Reload desktop edits safely (M, F09). Read `apps/golden-cli/dev`. Needs M3-E. Change a body and then an ABI and verify state policy.
- [ ] **M7-02** Refresh browser sessions (M, F09). Read `apps/golden-cli/dev`. Needs M3-E. Reject stale asset generations after an edit.
- [ ] **M7-03** Select physical and simulated devices (M, F09). Read `apps/golden-cli`. Needs M3-E. Refuse an ambiguous selection without prompting.
- [ ] **M7-04** Explain build errors (S, F09). Read `apps/golden-cli`. Needs M3-E. Snapshot text and JSON for five induced failures.
- [ ] **M7-05** Inspect service activity (M, F09). Read `apps/golden-cli/dev`. Needs M3-E. Follow a denied request without exposing its payload.
- [ ] **M7-06** Drive end-to-end scenarios (M, F09). Read `bench`. Needs M3-E. Replay the same trace twice and diff terminal states.
- [ ] **M7-07** Align blank starters (M, F09). Read `templates`. Needs M3-E. Check keyboard flow and both appearances per host.
- [ ] **M7-08** Create a tray starter (M, F09). Read `templates`. Needs M3-E, M5-02. Start and quit twice without stale registrations.
- [ ] **M7-09** Create a cross-device starter (M, F09). Read `templates`. Needs M4-E. Switch hosts and compare logic hashes.
- [ ] **M7-10** Add selected packages (M, F09). Read `apps/golden-cli`. Needs M3-E. Cancel a preview without editing the lock.
- [ ] **M7-11** Preview upgrades (M, F09). Read `apps/golden-cli`. Needs M3-E. Fail a migration and restore the original lock.
- [ ] **M7-12** Publish editor completion (S, F09). Read `docs`. Needs M3-E. Open a clean editor and diagnose a misspelled key.
- [ ] **M7-13** Limit parallel agent load (M, F09). Read `apps/golden-cli/dev`. Needs M3-E. Compare two concurrent warm tasks without store contention.
- [ ] **M7-14** Measure agent task completion (M, F09). Read `bench`. Needs M7-01, M7-02, M7-03, M7-04, M7-05, M7-06. Publish waits, builds and failures per task.
- [ ] **M7-15** Attribute runtime costs (M, F14). Read `apps/golden-cli/dev`. Needs M3-E. Detach and verify no remaining observer.
- [ ] **M7-16** Publish agent reference data (S, F09). Read `docs`. Needs M3-E. Resolve three sample errors offline.

**Exit** — A newcomer creates, debugs and tests from docs alone and agent trials publish wait time.

**Demo** — Start from an empty checkout and fix an induced SDK error.

## M8 Packaging, signing and updates

Ship recoverable artifacts with verifiable provenance. Prerequisites — M5, M6, M7. Tracking epic M8-E.

- [ ] **M8-01** Resolve build and bundle recipes (M, F10). Read `apps/golden-cli`. Needs M5-E, M6-E, M7-E. Compare dry manifests and reject conflicting host files.
- [ ] **M8-02** Tune release-only profiles (M, F10). Read `apps/golden-cli/bundle`. Needs M8-01. Launch on an old CPU and confirm dev flags unchanged.
- [ ] **M8-03** Assemble macOS artifacts (M, F10). Read `apps/golden-cli/bundle`. Needs M8-01. Mount, install and launch on a clean Mac.
- [ ] **M8-04** Verify Apple distribution (M, F10). Read `apps/golden-cli/bundle`. Needs M8-03. Inspect nested identities and validate ticket offline.
- [ ] **M8-05** Assemble Windows installers (M, F10). Read `apps/golden-cli/bundle`. Needs M8-01. Install, repair and uninstall without touching user files.
- [ ] **M8-06** Verify Windows signatures (M, F10). Read `apps/golden-cli/bundle`. Needs M8-05. Reject a modified installer before launch.
- [ ] **M8-07** Package Linux distributions (M, F10). Read `apps/golden-cli/bundle`. Needs M8-01. Install in clean distro fixtures and compare resource hashes.
- [ ] **M8-08** Export an iOS archive (M, F10). Read `apps/golden-cli/bundle`. Needs M8-01. Capture TestFlight processing receipt after human submission.
- [ ] **M8-09** Export Android test artifacts (M, F10). Read `apps/golden-cli/bundle`. Needs M8-01. Capture Play internal receipt and install a test APK with approval.
- [ ] **M8-10** Publish static web output (M, F10). Read `apps/golden-cli/bundle`. Needs M8-01. Load from a non-root origin and refresh offline.
- [ ] **M8-11** Validate icons and splash resources (M, F10). Read `apps/golden-cli/bundle`. Needs M5-E, M6-E, M7-E. Reject a missing source and inspect output dimensions.
- [ ] **M8-12** Verify signed channel metadata (L, F10). Read `pkg/golden/update`. Needs M5-E, M6-E, M7-E. Reject wrong-channel, expired, replayed and unsigned feeds.
- [ ] **M8-13** Stage resumable downloads (M, F10). Read `pkg/golden/update`. Needs M8-12. Resume through transport loss and reject altered bytes.
- [ ] **M8-14** Recover interrupted installs (L, F10). Read `pkg/golden/update`. Needs M8-13, M8-04, M8-06, M8-07. Kill each step and recover without lowering the trusted floor.
- [ ] **M8-15** Apply bounded deltas (M, F13). Read `pkg/golden/update`. Needs M8-14. Use a verified full fallback after a corrupt patch.
- [ ] **M8-16** Separate release channels (M, F10). Read `pkg/golden/update`. Needs M8-12. Decline a beta offer without changing stable state.
- [ ] **M8-17** Rehearse release automation (L, F10). Read `apps/golden-cli/bundle`. Needs M8-02, M8-04, M8-06, M8-07, M8-08, M8-09, M8-10, M8-11, M8-14, M8-15, M8-16. Prove forks cannot request secrets and replay all installation receipts.

**Exit** — Desktop install, update and rollback pass, web deploys and approved test builds reach TestFlight and Play internal testing.

**Demo** — Interrupt a signed upgrade on each desktop and verify recovery receipts.

## M9 Quality hardening

Prove budgets and release safety on reference devices. Prerequisites — M8. Tracking epic M9-E.

- [ ] **M9-01** Enforce final device budgets (M, F11). Read `bench`. Needs M9-02, M9-03, M9-04, M9-11, M9-14. Fail one seeded excess per metric.
- [ ] **M9-02** Soak idle processes (M, F11). Read `bench`. Needs M8-E. Report zero attributed idle work and no retained growth.
- [ ] **M9-03** Exercise older hardware (L, F11). Read `bench`. Needs M8-E. Capture cold starts and resource traces under pressure.
- [ ] **M9-04** Scale the edit loop (M, F11). Read `bench`. Needs M8-E. Verify the warm check ceiling and publish fan-out.
- [ ] **M9-05** Fuzz config and links (L, F11). Read `pkg/golden/perm`. Needs M8-E. Replay minimized invalid inputs without side effects.
- [ ] **M9-06** Fuzz update parsing (L, F11). Read `pkg/golden/update`. Needs M8-E. Reject invalid input before staging.
- [ ] **M9-07** Fuzz bridge lifetimes (L, F11). Read `pkg/golden/native`. Needs M8-E. End each trace with balanced ownership.
- [ ] **M9-08** Review production trust (M, F11). Read `pkg/golden/perm`. Needs M8-E. Block promotion on unresolved findings or missing crypto assurance.
- [ ] **M9-09** Inventory release dependencies (M, F11). Read `apps/golden-cli/bundle`. Needs M8-E. Detect an unknown archive digest or missing notice.
- [ ] **M9-10** Rehearse crash recovery (L, F11). Read `bench`. Needs M8-E. Recover exact committed data after every cut.
- [ ] **M9-11** Certify real devices (M, F11). Read `bench`. Needs M8-E. Reject a simulator-only official row.
- [ ] **M9-12** Audit accessible tooling (M, F11). Read `templates`. Needs M8-E. Pass focus, contrast, screen reader and reduced-motion checks.
- [ ] **M9-13** Localize framework messages (S, F11). Read `docs`. Needs M8-E. Run long and RTL fixtures without altering JSON keys.
- [ ] **M9-14** Compare equivalent workloads (M, F11). Read `bench`. Needs M8-E. Report cold, warm, idle and runtime results including losses.
- [ ] **M9-15** Audit service coverage (M, F11). Read `bench`. Needs M8-E. Reject missing promised cells and silent fallbacks.

**Exit** — Every PRD measure passes or has an approved documented performance exception with expiry, with no unresolved safety failures.

**Demo** — Show raw traces including a losing comparison and a blocked regression.

## M10 Documentation, beta and release

Make supported configurations independently reproducible. Prerequisites — M9. Tracking epic M10-E.

- [ ] **M10-01** Publish the docs site (S, F12). Read `docs`. Needs M9-E. Verify links and keyboard access offline.
- [ ] **M10-02** Test six quickstarts (S, F12). Read `docs`. Needs M9-E. Replay each guide from a clean image.
- [ ] **M10-03** Guide host selection (S, F12). Read `docs`. Needs M9-E. Select a valid tuple and diagnose an impossible one.
- [ ] **M10-04** Catalog service guides (S, F12). Read `docs`. Needs M9-E. Compile all guide snippets and find a denied example per service.
- [ ] **M10-05** Check public API coverage (M, F12). Read `docs`. Needs M9-E. Fail a deliberately undocumented function.
- [ ] **M10-06** Guide Tauri and Electron migration (S, F12). Read `docs`. Needs M9-E. Move a fixture with its scoped file denial intact.
- [ ] **M10-07** Guide Flutter migration (S, F12). Read `docs`. Needs M9-E. Run the migrated fixture on two target families.
- [ ] **M10-08** Qualify three examples (M, F12). Read `bench`. Needs M9-E. Collect CI runs for each declared tuple.
- [ ] **M10-09** Guide plugin authors (S, F12). Read `docs`. Needs M9-E. Submit a mock entry and reject a missing fake.
- [ ] **M10-10** Publish support and migration rules (S, F12). Read `docs`. Needs M9-E. Trace a breaking version to its note and rewrite decision.
- [ ] **M10-11** Run an external beta (S, F12). Read `docs`. Needs M10-02, M10-03, M10-04, M10-05, M10-08, M10-09, M10-10. Verify two independent teams shipped with the beta.
- [ ] **M10-12** Rehearse release checks (L, F12). Read `bench`. Needs M10-01, M10-06, M10-07, M10-11. Block a mock release with a known data-loss bug.
- [ ] **M10-13** Prepare evidence-based launch notes (S, F12). Read `docs`. Needs M10-12. Trace each claim to a repeatable receipt without publishing.

**Exit** — External beta developers ship apps and the release checklist passes for the declared maturity level.

**Demo** — Replay an external setup and a human-reviewed release rehearsal.

## Later

- [ ] **LATER-01** Record evidence for a possible future UI library (S, F01). Needs M2-E. Record unresolved gaps and a threshold for a separate proposal only. No milestone or UI work.

## Open questions

Which hardware will anchor gates and which pins will pass the two-host test? M0 owns evidence. Insert real issue links after approved synchronization.
