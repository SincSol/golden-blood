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

Windows and Linux remain UNVERIFIED in [#6](https://github.com/SincSol/golden-blood/issues/6). Web linking awaits [#7](https://github.com/SincSol/golden-blood/issues/7). iOS and Android cross-builds await [#8](https://github.com/SincSol/golden-blood/issues/8). The native smoke executable is a host probe only. No Golden CLI, real adapter, conformance directory, or reload implementation exists yet. Those future commands remain UNVERIFIED. App performance is tracked separately in [#2](https://github.com/SincSol/golden-blood/issues/2).
