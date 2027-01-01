# Blood capabilities
Blood is pre-alpha. Pin the compiler and the dependency graph.<br>
The compiler can target six families. Each app still needs a working host.<br>
Explicitly restrict every workspace member, including test helpers.<br>
Keep native dependencies small enough to review by symbol.<br>
M0 must verify this source review against a released compiler.

## Evidence boundary

No compiler on PATH. Git clones failed DNS resolution. Read individual files and recursive trees through GitHub at [c2fb934](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/README.md) instead of the earlier 5bbcda5. These are source observations, never local runs. [0.0.30](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/releases/v0.0.30.md) was the latest [release](https://github.com/anomalyco/blood/releases/tag/v0.0.30) returned. Its [package guide](https://github.com/anomalyco/blood/blob/v0.0.30/docs/guide/packages.md) and UI sources differ from head. Start M0-03 at that tag, test separate 0.0.28 partner lanes, and promote only a pin with evidence. All CLI executions and target compatibility here are UNVERIFIED locally.

## Compiler targets

Cells assess documented output and maturity, separately. Source is the [target list](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/targets.md), not green app builds. “Partial” includes experimental or cross-only paths.

Target | Compiler output described | Mature native host evidence in compiler docs
---|---|---
macOS arm64 | [yes · exe, staticlib](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/targets.md) | [yes · CI, macOS 15+, Apple Clang 17+ or Clang 18+](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/README.md)
Windows x64 | [yes · exe, cdylib](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/targets.md) | [partial · experimental CI, 10/11](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/README.md)
Linux x64 | [yes · exe, staticlib](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/targets.md) | [yes · glibc 2.27+, Clang 16+](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/README.md)
Linux arm64 | [yes · exe, staticlib](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/targets.md) | [partial · cross build and QEMU](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/targets.md)
Web wasm32-unknown | [yes · wasm32 Clang and wasm-ld](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/targets.md) | [partial · preview CI](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/targets.md)
iOS arm64 and sim arm64 | [yes · staticlib on Mac with Xcode, 17.4+](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/targets.md) | [partial · cross only](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/targets.md)
Android arm64 | [yes · cdylib, NDK API 28+](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/targets.md) | [partial · cross only](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/targets.md)
Mac x64 and Windows arm64 | [yes · exe](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/targets.md) | [no · cross only](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/targets.md)

## What a workspace buys us

The [package guide](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/guide/packages.md#L27) groups package.blood members in workspace.blood. Resolve first-party sources via .Blood, local members by name or .Path and external packages by .Git revision. Commit package.lock. `blood pkg search` searches an offline catalog. A universal registry assumption is unnecessary. Use `blood map` and `blood show` to inspect the selected packages.

- Declare `caps: []` for pure logic. Omission is permissive locally and restrictive when fetched. Bound each workspace member and dependency edge explicitly. Include test_caps in test review. Caller-supplied services can cross this boundary.
- A file provider needs .Fs, a socket provider .Net, and a helper .Process. Check the full closure for .Clock, .Scheduler, .Random, .Env, .Stdio, .Tty and .Db. Use Dep.caps for direct fetched dependencies. A transitive grant needs a root path via a direct dependency and matching source. Merge by final package. Fetched grants are ignored. Never grant a direct dependency via a transitive Grant.
- [FFI guide](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/guide/ffi.md) requires symbol declarations and separate external allow_ffi or callback approval. Review selectors, link flags and native archives too. These are trust decisions.
- One source tree with common packages and separate explicit target roots is plausible. One combined dependency closure is unsafe when hosts conflict. M0-12 must check the six by two matrix, missing grants, same-name packages and fetched vs local semantics. M3-03 may write a reviewed minimal manifest diff at setup only. Fail on ambiguous paths, new authority or drift. No mutation on check.

## Inventory and cost

[Package tree](https://github.com/anomalyco/blood/tree/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg) contains http, tls, crypto, bsqlite, sql, toml, jsonschema, jni, objc, watch, log, otel, zip and verify. Presence is not platform support. Check selected versions in M0-03 and each consumer task. [AWS-LC manifest](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/pkg/crypto/awslc/package.blood#L47) lists eight checksum-pinned targets including iOS device, simulator and Android, with no Wasm entry. [README](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/README.md#L229) recommends the wrappers but notes missing audit. [Release warning](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/releases/v0.0.30.md) is stronger. Block production crypto pending M9 review.

[Workflow](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/compiler-workflow.md) documents path-scoped checks, lint, tests, release-default build, explicit development mode and one external store per checkout. Default cache is $HOME/.cache/blood on Unix (the home directory’s .cache/blood) and %LOCALAPPDATA%\blood\cache on Windows. [Worker override](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/compiler/drive_core/host.blood#L397) is BLOOD_JOBS. [Defaults](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/blood-defaults.md) describe per-thread retention and x86-64-v3 including AVX2. Try BLOOD_CPU=generic for shipped x64 and check every linked library on older hardware. [Performance guide](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/guide/perf.md) describes --self-profile and profile comparison. Run and test defaults on each pin remain UNVERIFIED.

## Upgrade risk

[0.0.29](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/releases/v0.0.29.md#L115) lists 103 automatic renames and 262 notes. [0.0.30](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/releases/v0.0.30.md) raises non-Windows Arm64 Clang floors even with zero reported public API changes. Review [rewrite](https://github.com/anomalyco/blood/blob/c2fb934bad99ffe5f5f7a9aa302623728a245ba4/docs/guide/upgrading.md) previews on a clean branch, handle manual notes, rebuild archives, rerun conformance, grants and paired benchmarks before changing a pin. Keep last good lock and binaries. Support a documented manual migration when rewrite is unavailable.

## Open questions

Which released pin supports both hosts without patching? Can prebuilt archives cover even the UI host shims? M0-03 and M0-16 must publish the exceptions or block promotion.
