# Submit an adapter

Start with one host, one target and one reproducible counter.<br>
Keep window ownership with the selected host pending [the mobile decision](adr/0002.md).<br>
Keep presentation code in the adapter or example.<br>
Test cancellation and shutdown before claiming support.<br>
A build alone leaves the target planned.

## Assemble the submission

1. Record the adapter's licence, owner, library revision and compiler pins. Include your exact source lock, supported OS floor, SDK, architecture and graphics driver. Review [library eligibility](research/UI_LIBRARIES.md).
2. Start from [the recipe fixture](../adapters/contract/manifest/recipe_tests.blood). Declare schema, major and adapter version. Supply distinct recipes for declared targets. Each needs a single bootstrap owner, minimum SDK, optional operations and relative host files with content and ABI digests. Compute installed receipts independently. Record link requirements and supported compiler versions. A file path matching the manifest is insufficient.
3. Name the host thread and wake operation. Describe the exact handle borrowing interval. Use [the port](../adapters/contract/port.blood) to validate each queued completion. Cancel the old generation before detach. Close each native listener once. Never post work to a retired view.
4. List every service overlap. Submit all candidates to [the registry](../adapters/contract/providers/select.blood) before installing a native callback. Verify first registration, duplicate refusal and denial before delivery even for a host provider.
5. Wire the same [counter logic](../examples/counter/logic/count.blood) without modifications. Record its tree hash before and after the host switch. Keep presentation, configuration, lock and recipe diffs separate.

## Offline checks

Run from the repository root with the pinned Blood compiler.

```sh
blood check --frozen
blood test adapters/contract
blood test adapters/contract/manifest
blood test adapters/contract/providers
blood test adapters/contract/tests
blood test examples/counter/headless
python3 -B tools/ci/boundaries.py
git rev-parse HEAD:examples/counter/logic
```

Require the same count on both replays and a rejected stale lease, duplicate owner, altered digest and unauthorized dispatch. Feed actual receiver observations to [the conformance verifier](../adapters/contract/tests/replay.blood). For an unsupported capability, record the typed refusal separately. Never invent a successful observation to fill a gap.

## Real-host proof

Attach a reproducible command, source commit, measured result and immutable job link per declared tuple. Publish sanitized event counts and separate real displays, simulated inputs, emulators and devices. The [portable guide](PORTABLE.md) covers the CLI. The [standalone matrix](../bench/hosts/README.md) supplies controls. Compare the same workload, machine, compiler and driver. Include startup, service latency, idle wake counts, resident bytes, binary size and the paired edit report.

Target | Real evidence to capture
---|---
macOS | Launch, menu identity, two hide and restore cycles, wake, quit and one teardown.
Windows | Increment on the existing pump, queue a result and close. Verify no second dispatch.
Linux | Identify X11 or Wayland. Test missing renderer and post-idle increment separately.
Web | Record browser version, Wasm and host assets, visibility, listener count after reload and teardown.
iOS | Follow the [two-generation scenario](../bench/hosts/ios/README.md#device-gate) and check safe areas independently.
Android | Follow [Activity replacement](../bench/hosts/android/README.md#remaining-device-trace) with keyboard both hidden and open.

## Classify each target

The [support policy](https://github.com/SincSol/golden-blood/blob/dd26c01038202ce5f4bb817a20ac9e2dc80548f4/PRD.md) applies per tuple. Planned carries no support promise. Community needs a named outside maintainer and published passing receipts. Official needs repository ownership and blocking conformance for every declared tuple. Missing or stale proof prevents promotion. Retest when a compiler, host, owner, driver or SDK changes.

## Reviewer exercise

Without reading the answer first, classify this submission and identify which check must stop first. Record your classification and reason on the review.

A Linux adapter declares schema 1, contract 1 and a pinned library and compiler. Its sole recipe declares SDK 2.27 and lists both App and Library as bootstrap owners. The author supplied a build log and one headless run. No driver or live shutdown evidence accompanies it.

<details>
<summary>Expected review</summary>

Keep the target planned. Reject the two bootstrap owners as Conflict before using the artifact. Ask for one owner and verified asset receipts. Even a corrected build needs a driver record, real-host shutdown proof and the applicable maintenance commitment before promotion.

</details>
