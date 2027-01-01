# M0-12 · Permission grants

Run `python3 -B bench/grants/probe.py` with Git and Blood 0.0.30 on PATH. Expect three accepted graphs and twelve refusals. Each refusal must match a specific compiler diagnostic. A different result fails the probe. The script creates two temporary Git sources, permits local file transport for those subprocesses and uses disposable stores. It never invokes a callback or reads a host variable through Blood.

## What the compiler checked

The same leaf declares `.Env` and an FFI symbol for `probe_callback`. The exported function calls a plain helper. Callers use the helper. Each positive case runs `blood pkg lock` and `blood check --frozen`. Each negative case changes one manifest, keeps the lock, reruns the frozen check and restores the manifest.

| Graph | Change | Observed refusal on macOS arm64 |
| --- | --- | --- |
| Two consumers → fetched relay → fetched leaf | Remove the root grant | Missing approval via relay → leaf |
| Same | Remove the grant's environment capability | Env beyond root grant |
| Same | Remove FFI together with its dependent callback list | allow_ffi beyond root grant |
| Same | Remove FFI while retaining callbacks | Callbacks require allow_ffi |
| Same | Clear just the callback list | probe_callback beyond root grant |
| Same | Remove the direct edge capability from alpha, then separately from beta | Each edge fails for Env even with the other consumer authorized |
| Standalone → fetched leaf | Remove FFI and callback list, clear just the callback list, or remove Env | Three direct edge failures for allow_ffi, probe_callback and Env respectively |
| Workspace → local leaf | Remove the edge capability | Consumer must grant .Env |
| Workspace → local leaf | Add the same FFI and callback approval used on the fetched edge | Callback approval requires an external dependency |

The local leaf checked without an external FFI approval. A separate local member with `caps: []` checked a helper taking `needs { std.sys.Env }` from its caller. Checking a declaration proves neither access to the real environment nor isolation of native code. See the [package guide](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/docs/guide/packages.md) and [FFI guide](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/docs/guide/ffi.md) at the compiler tag.

## Decision for review

Keep both layers in ADR 0006. Require explicit caps on every member, review root grants and exact callback names, and show the resulting authority for each consumer. Never silently expand grants. Keep privileged services behind scoped runtime checks. Avoid passing raw host services to plugins. Treat native code and local members as trusted inputs. Recheck a fetched copy before releasing a plugin. Shared workspace approval alone cannot establish per-app runtime isolation.

## Measurements and gaps

On macOS 26.6.2 arm64, Blood 0.0.30 build 76630ce8 with one worker, these five warm no-edit wall times include process startup in milliseconds.

| Graph | Samples |
| --- | --- |
| Transitive | 9.4, 7.2, 7.2, 7.4, 7.4 |
| Direct | 8.1, 7.0, 6.6, 6.8, 6.8 |
| Local | 8.0, 7.0, 6.6, 6.8, 6.9 |

All are below 500 ms for this narrow check. Use [the edit benchmark](../edit/README.md) for changes to source. This fixture has no app or framework, so the 3 s test and reload, 5 s development build, 100 ms added check and 10% rebuild budgets remain UNVERIFIED here.

[Desktop CI](../../.github/workflows/desktop.yml) repeats the compiler check on macOS, Linux and Windows. Inspect each job for its host results. Blood 0.0.30 `check --help` has no target selector. Web, iOS and Android share manifest review but target-specific enforcement, native linkage and OS permissions remain UNVERIFIED. The separate mobile and Web jobs compile a different probe.
