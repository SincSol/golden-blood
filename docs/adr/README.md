# M0 · Dependency and decision review

Keep Blood 0.0.30 on the framework workspace.<br>
Keep Blood 0.0.28 isolated for the pinned partner fixtures.<br>
Treat upstream default branches as candidates until rerun against immutable revisions.<br>
The results below support engineering choices only within the tested scope.<br>
Leave [M0-19](https://github.com/SincSol/golden-blood/issues/21) and the [epic](https://github.com/SincSol/golden-blood/issues/5) open until their remaining evidence is in.

## Pin ledger

Review snapshot taken 1 January 2027. The role in the last column owns the proposed check and rollback. Each row's current pin is also its rollback revision. Restore its compiler, SDK recipe and dependency lock together in a normal reviewed commit. Never silently move a broken host to a different compiler or UI library.

Dependency | Current pin and result | Candidate inspected | Owner and reason to restore
---|---|---|---
Blood and ui | [0.0.30](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309) · [workspace](../../bench/toolchain/README.md), [loop](../../bench/hosts/blood_ui/README.md) | [d95c02d](https://github.com/anomalyco/blood/commit/d95c02db0124458ea91ebd05c5aee07279930427) · linker and driver changes. No candidate compiler run. | Toolchain maintainer · changed grants, new link failures, stale output or mismatched state receipts
Partner Blood | [0.0.28](https://github.com/anomalyco/blood/tree/c3b7430d145ebedb7248e0b92a86780d14c8c211) · isolated [archive verification](../../tools/ci/blood.py) | The two UI candidates request different toolchains. No shared upgrade is inferred. | CI maintainer · failed frozen install or changed dependency origin
zrowui | [0.4.1](https://github.com/StringNick/zrowui/tree/82a923a3f997e45214d17cb4e84adb0e420b96d8) · [attachment](../../bench/hosts/zrowui/README.md) | [479e784](https://github.com/StringNick/zrowui/blob/479e7840785d7d8163ce6553743ea186160c7314/workspace.blood) requests 0.0.29. The [0.4.2 tag](https://github.com/StringNick/zrowui/blob/5d4366b14e076f6f5963830a9018b2d9d51966c5/workspace.blood) also requests 0.0.29. Both candidates retain the [corner API](https://github.com/StringNick/zrowui/blob/5d4366b14e076f6f5963830a9018b2d9d51966c5/pkg/platform_macos/c/window_view.inc#L110) and [DirectWrite include](https://github.com/StringNick/zrowui/blob/5d4366b14e076f6f5963830a9018b2d9d51966c5/pkg/text_engine/c/win_dwrite.c#L22). SDK compatibility remains UNVERIFIED. | Adapter maintainer · extra wake, lost result, duplicate tray or new SDK failure
RaktUI | [0.0.3](https://github.com/rbaljinder/RaktUI/tree/183d93c1fd254bd9915a28891b3c7313804e04cc) · [counter](../../bench/hosts/README.md) | [b2c8a09](https://github.com/rbaljinder/RaktUI/blob/b2c8a09100d4bed74f9c3b326703db26708bea14/workspace.blood) requests 0.0.30. Probe below. | Adapter maintainer · duplicate ui identity, changed vendored boundary or failed interaction
BloodUI | No approved pin | [abb49de](https://github.com/Mail-0/BloodUI/tree/abb49de135d6be92ccf26517632d251e147f651f) still lacks established project licence coverage. | Maintainer · keep excluded from downloads, CI and distribution pending licence review
Zroship | [0f4a464](https://github.com/StringNick/zroship/tree/0f4a4646ea5a33c20a431193880a6e665561f1b7) · [five offline controls](../research/FRAMEWORK_PARITY.md) | [c58443c](https://github.com/StringNick/zroship/blob/c58443ccc02154474fd50984dd4a8e0f5919f454/workspace.blood) requests 0.0.29. Unqualified for releases. | Release manager · changed format, missing licence, failed integrity check or unexpected tool invocation

## RaktUI candidate on macOS

I checked [the candidate counter](https://github.com/rbaljinder/RaktUI/blob/b2c8a09100d4bed74f9c3b326703db26708bea14/examples/counter/app/main.blood) on an M4 Pro with macOS 26.6.2, SDK 26.5 and Blood 0.0.30 build 76630ce8. The fetch verified 15 dependencies. The [lock](https://github.com/rbaljinder/RaktUI/blob/b2c8a09100d4bed74f9c3b326703db26708bea14/package.lock) stayed unchanged at SHA-256 `be880d982c090f444078e8d624866e41e5884824dc34eca5a8d7267025586ab6`. Check and development build passed. The unstripped output was 9,929,825 bytes. I did not launch it. Interaction, first frame, reload and all other targets remain UNVERIFIED for this revision.

Use a fresh checkout of b2c8a09, a clean Blood v0.0.30 source checkout at `BLOOD_PKG_OFFICIAL_REPO` and separate empty directories for `BLOOD_CACHE_DIR` and `BLOOD_PKG_CACHE`. Set `OUT` to an unused path outside the source tree. Run from the candidate root.

```sh
export BLOOD_JOBS=1
blood --version
blood pkg fetch
git diff --exit-code -- package.lock
shasum -a 256 package.lock
blood check --frozen examples/counter/app/main.blood
blood build --dev --frozen counter.main -o "$OUT"
stat -f %z "$OUT"
git status --porcelain
```

## Decision evidence

The original records live on the [planning branch](https://github.com/SincSol/golden-blood/tree/dd26c01038202ce5f4bb817a20ac9e2dc80548f4/docs/adr). This is a review of evidence for those proposals. It makes no API or platform promise. “Retain” recommends a policy. “Hold” identifies a missing prerequisite. Neither changes a proposal's approval status.

Decision and proposed owner | Recommendation | Evidence and next verification
---|---|---
[D1](https://github.com/SincSol/golden-blood/blob/dd26c01038202ce5f4bb817a20ac9e2dc80548f4/docs/adr/0001.md) · architecture | Retain one host | [Duplicate package control](../../bench/toolchain/README.md) and [dependency boundary](../../tools/ci/test_boundaries.py). Fail on ambiguous host selection.
[D2](https://github.com/SincSol/golden-blood/blob/dd26c01038202ce5f4bb817a20ac9e2dc80548f4/docs/adr/0002.md) · platform | Hold native ownership | [Desktop delivery](../../bench/hosts/blood_ui/README.md) passed. Require [scene recreation](../../bench/hosts/ios/README.md) and [Activity replacement](../../bench/hosts/android/README.md) without obsolete listeners. The [iOS](../../bench/hosts/ios/trace.py) and [Android](../../bench/hosts/android/trace.py) replays use synthetic inputs.
[D3](https://github.com/SincSol/golden-blood/blob/dd26c01038202ce5f4bb817a20ac9e2dc80548f4/docs/adr/0003.md) · adapters | Retain both first hosts | [Independent zrowui queues and tray](../../bench/hosts/zrowui/README.md) need no second dispatcher. Prove a live swap before contract freeze.
[D4](https://github.com/SincSol/golden-blood/blob/dd26c01038202ce5f4bb817a20ac9e2dc80548f4/docs/adr/0004.md) · adapters | Retain isolated RaktUI, licence gate and optional webview | [Standalone counters](../../bench/hosts/README.md) and [policy simulation](../research/bridge.md). Require actual webview navigation traces later.
[D5](https://github.com/SincSol/golden-blood/blob/dd26c01038202ce5f4bb817a20ac9e2dc80548f4/docs/adr/0005.md) · core | Retain UI-free logic | [Headless graph](../../bench/edit/fixture.py). Require an identical logic tree hash across three adapters in M2.
[D6](https://github.com/SincSol/golden-blood/blob/dd26c01038202ce5f4bb817a20ac9e2dc80548f4/docs/adr/0006.md) · security | Retain two permission layers | [Grant failures](../../bench/grants/README.md) establish compiler enforcement only. Test runtime scopes separately.
[D7](https://github.com/SincSol/golden-blood/blob/dd26c01038202ce5f4bb817a20ac9e2dc80548f4/docs/adr/0007.md) · plugins | Retain selected static plugins | [Archive probe](../../bench/archives/README.md) and import gate. Development images are test inputs. Verify omitted plugin symbols in M3.
[D8](https://github.com/SincSol/golden-blood/blob/dd26c01038202ce5f4bb817a20ac9e2dc80548f4/docs/adr/0008.md) · security | Retain production hold | [Tamper controls](../research/FRAMEWORK_PARITY.md) establish fixture behavior only. Require assurance review before any production binding.
[D9](https://github.com/SincSol/golden-blood/blob/dd26c01038202ce5f4bb817a20ac9e2dc80548f4/docs/adr/0009.md) · release | Retain replaceable backend | [Format review](../research/FRAMEWORK_PARITY.md) found unsigned Windows output and a limited fallback path. Require clean-machine recovery in M8.
[D10](https://github.com/SincSol/golden-blood/blob/dd26c01038202ce5f4bb817a20ac9e2dc80548f4/docs/adr/0010.md) · toolchain | Retain separate edit and release paths | [Manifest misses](../research/PERFORMANCE_BASELINE.md), [paired controls](../../bench/loop/README.md) and [reload policy](../../bench/reload/README.md). A state hash alone misses changed exports and grants. One Linux Blood ui exchange passed. Use restart by default on unverified hosts.
[D11](https://github.com/SincSol/golden-blood/blob/dd26c01038202ce5f4bb817a20ac9e2dc80548f4/docs/adr/0011.md) · runtime | Hold measured idle claims | [Counter observations](../../bench/hosts/README.md) cannot attribute resource costs to Golden. Require paired idle tests, pool retirement and memory-pressure evidence.

## Candidate checklist

1. Record repository, exact commit, revision of the toolchain, SDK and licence. Review manifest, native inputs, permissions and release notes before executing any candidate. Keep a clean checkout and an independent store.
2. Confirm the [compiler probe](../../bench/toolchain/README.md), frozen graph, denied access controls and [UI import gate](../../CONTRIBUTING.md). Compare changed package names and command behavior before updating pins.
3. Test macOS, Windows and Linux separately. Repeat worker delivery, teardown, tray ownership and the standalone counter. Track SDK blocks independently. Repeat [state and callback tests](../../bench/reload/README.md) with matched compiler versions.
4. On Web run the [Wasm import check](../../tools/ci/web.mjs) and require a browser interaction before claiming UI support. For iOS and Android repeat [cross-build checks](../../tools/ci/mobile.py) plus real lifecycle traces. Missing device evidence stays UNVERIFIED.
5. Compare edit distributions, uncached verdicts, archive receipts and output sizes. Record first-frame, idle and wake-up gaps. Review every new dependency and permission, document migration and name the last known working tuple.
6. Move one pin per review. If a control regresses, restore the prior tuple and replay the failing case. Keep signatures, keys and store credentials outside these tests. Do not assign responsibility to upstream maintainers without agreement.

## Open questions

Can both mobile shells retire the old callback target before publishing a new one? Which UI hosts can acknowledge the first updated frame after draining callbacks? These questions keep the ownership and reload reviews open.
