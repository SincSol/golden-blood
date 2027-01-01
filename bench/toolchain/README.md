# M0-03 · Blood toolchain probe

The root workspace pins Blood 0.0.30 and has no external packages. It contains two test fixtures only. An empty member list checks successfully but `blood test` refuses it with “no matching tests”. A real assertion keeps a green workspace check meaningful.

The tiny consumer imports a package named `golden.perm`. Both members and the dependency edge declare empty capabilities. This fixture reserves no API. Remove it before adding the real permission package. The duplicate-name check constructs two empty manifests named `ui` in a disposable directory. It never loads partner code.

## Reproduce

Use Python 3.10+ and absolute paths to the two Blood executables. Run from the repository root.

```sh
python3 bench/toolchain/verify.py /path/to/0.0.30/blood
python3 bench/toolchain/verify.py /path/to/0.0.28/blood --partner
```

The verifier copies the fixture into a fresh temporary workspace with its own cache. The partner lane changes only that copy’s pin. Each run checks the version, reads help and guides, regenerates and compares the lock, checks frozen resolution, exercises file-scoped checks, lint and tests, inspects the package graph, builds and runs the development executable, then expects the duplicate package error. It exits nonzero on a missing negative control. Add `--compare-modes` for the one-off default and release comparison. No release build is needed during normal edits.

For day-to-day changes use the pinned compiler directly.

```sh
blood check --frozen
blood lint bench/toolchain/probe/main.blood
blood test bench/toolchain/probe/main.blood
blood build --dev toolchain_probe.main -o /tmp/golden-probe
```

## Evidence

On macOS 26.6.2 arm64 with Xcode 26.6 and the 26.5 SDK both [0.0.30](evidence/macos-arm64-0.0.30.txt) and [0.0.28](evidence/macos-arm64-0.0.28.txt) passed from clean copies. Each ran one test and refused the second `ui` identity with exit 1 and `workspace_refused`. Both compiler runs used BLOOD_JOBS=1. The text files contain actual help and verification output, including executable bytes before stripping. The two release-sized artifacts need not be byte-identical. Blood’s [0.0.30 workflow](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/docs/compiler-workflow.md#L75) documents the release default. Use explicit development mode.

Release archives verified against GitHub’s asset SHA-256 values before extraction on this Mac.

- [0.0.30 macos-arm64](https://github.com/anomalyco/blood/releases/tag/v0.0.30) `302e8fa1c7cdf15822870f8c4577eb7fd1f4796f06beedba6f545f2ac55007ed`
- [0.0.28 macos-arm64](https://github.com/anomalyco/blood/releases/tag/v0.0.28) `67037f4b13d6e8eacfd9f320dac2a02f9f6fe393263bed06d02ba281db2d9ee1`

## Verified target coverage

These runs passed on [main at cc24de7](https://github.com/SincSol/golden-blood/commit/cc24de7c1a96f46c62bab909d53486e7c03b2fa3) with the pinned compiler. Each job includes a negative control.

| Target | Evidence | Limit |
| --- | --- | --- |
| macOS, Windows, Linux | [Desktop jobs](https://github.com/SincSol/golden-blood/actions/runs/53159873484) checked and linted the workspace, reused a test verdict, ran the development executable twice and rejected a broken member on each OS. | No desktop UI or interaction in the toolchain fixture. |
| Web | [Wasm job](https://github.com/SincSol/golden-blood/actions/runs/53159873502) verified a missing linker diagnostic, rejected an unwanted import and invoked the import-free probe in Node. | Browser behavior is separate. |
| iOS | [Apple job](https://github.com/SincSol/golden-blood/actions/runs/53159873491) verified an arm64 archive, entry point and deployment floor of 17.4, and rejected 17.3. | No device launch or signing. |
| Android | [NDK job](https://github.com/SincSol/golden-blood/actions/runs/53159873491) verified an arm64 shared object, export and API 28 note, and rejected API 27. | No Activity launch or signing. |

See [cross-build reproduction steps](../targets/README.md). The partner lane remains a separate compiler checkout. No Golden CLI, adapter conformance suite or reload implementation exists in this fixture.

## Starting cost of the bare compiler

Use the [pilot CSV](../results/macos-arm64/edit/pilot/runs.csv) and [measurement protocol](../edit/README.md). For each command select warm rows with node `leaf`, edit `body` and revision B then A. Divide elapsed nanoseconds by one million. These observations include process startup on the M4 Pro. The first test executed, the second used a cached verdict.

| Step | Target | Five packages, ms | Fifty packages, ms |
| --- | ---: | ---: | ---: |
| Check | ≤500 ms | 15.27, 9.07 | 85.21, 17.68 |
| Test | ≤3,000 ms | 498.43, 76.01 | 2,416.71, 1,979.37 |
| Development build | ≤5,000 ms | 139.45, 113.06 | 268.62, 212.76 |

Two samples cannot establish a release gate. The larger 30-sample check run missed 500 ms for manifest edits. See the [combined baseline](../../docs/research/PERFORMANCE_BASELINE.md) and [visible reload observation](../reload/README.md#visible-linux-control) for the 3 s reload target. Added check ≤100 ms and rebuild ≤10% require paired runs with the framework. They cannot be inferred from toolchain CI. The [M0 exit rehearsal](../../docs/M0.md) lists the remaining evidence. No timings are extrapolated to other hosts.
