# Contributing to Golden Blood

Start with the [foundations milestone](https://github.com/SincSol/golden-blood/milestone/1). Pick one issue and read its acceptance criteria. For a possible security problem, stop and follow [SECURITY.md](SECURITY.md) before posting anything.

## Prepare a change

Create a branch from current `main` and open one pull request against `main` per issue. Use a separate worktree for concurrent tasks. Keep the planning proposal on its own branch. Link the issue and use a commit subject such as `test(toolchain) Check duplicate package names [M0-03]`.

Install the exact Blood version from [workspace.blood](workspace.blood). See the [compiler probe](bench/toolchain/README.md) for a clean verification and the partner compatibility lane. Run the smallest affected checks after edits. For the included fixture, use these commands.

```sh
blood check bench/toolchain/probe/main.blood
blood test bench/toolchain/probe/main.blood
blood check --frozen
blood lint
blood test
python3 -B bench/edit/test_fixture.py
```

Build the affected development target before proposing an implementation change. Documentation edits only need relevant checks such as validating links, forms and example commands. Preserve warm stores. Keep generation, native compilation and release optimization out of the ordinary application edit loop.

## Review evidence

Share short, reproducible steps, exact revisions, expected behavior, actual results and missing evidence. Record which of macOS, Windows, Linux, Web, iOS and Android were affected. Distinguish cross-compilation, simulator runs and physical device checks. A successful build alone cannot establish usable UI or idle performance. For measurements, include units, sample counts and raw observations. Use the [benchmark protocol](bench/edit/README.md) or [standalone host notes](bench/hosts/README.md) as applicable.

Keep presentation in the selected UI library. Core and plugins must stay UI-independent. Test logic without a window. Discuss API, permission, dependency, licensing and platform changes before implementation. Do not import code without an appropriate licence. Do not weaken a test or budget to pass CI.

Submit sanitized examples and output. Never include private paths, customer content or keys. Do not sign, publish, upload to a store or merge a release without explicit human authorization. Treat CI output from untrusted changes as untrusted data.

## Check the UI boundary

With Blood 0.0.30 on PATH, run `python3 -B tools/ci/test_boundaries.py` and `python3 -B tools/ci/boundaries.py` at the workspace root. Expect the tests to pass and the second command to print “Blood workspace UI boundary passed”. A failing control in the tests produces `GB710 forbidden UI dependency — golden.plugin.tray -> helper -> local (zrowui_host)`. Move presentation code into an adapter. GB711 means the graph cannot be verified. Check the manifest, lock and compiler pin.

The [CI job](.github/workflows/boundaries.yml) checks the common manifest for macOS, Windows, Linux, Web, iOS and Android. It reads `blood pkg graph --json` and locked dependencies through offline `blood pkg info`. It follows local tests and resolved aliases, then production dependencies of external packages. The tests use real local graphs and simulated external metadata. Keep the adapter contract independent. Adapters, templates and examples can consume UI packages.

This checks declared dependencies in the root workspace. It cannot identify arbitrary renamed forks or code hidden in native archives. Review new dependencies and extend the known names when adding a library. Separate workspaces need their own invocation. Target compilation, device behavior and linked symbols require separate checks.
