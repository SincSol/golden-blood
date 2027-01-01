# Runtime regression checks

Run `python3 -B bench/runtime/test_gate.py`. The desktop PR job reproduces
every exact limit and a one-unit failure above each. [control.json](control.json)
contains synthetic values. The six target cases exercise parsing only.

Run `python3 -B bench/runtime/gate.py approved.json bare.json attached.json`
inside a retained trace directory. Use the control fields plus lane equal to
approved, bare and attached respectively. Read the previous accepted profile
from a trusted revision. Never promote the candidate automatically.
Keep the same hardware, driver, compiler, host adapter, target, app revision
and scene. Collect paired runs with identical clicks and power settings.
Retain the original first-frame timestamps and frame events next to each JSON
record. Use file links locally and archive all three files with native traces
before cleaning up the runner. Do not publish local paths.

- Compare the same fixed-workload instruction, copy and allocation totals
  against the approved profile. Any increase fails.
- Compare paired p95 first-frame time from process launch to presentation,
  settled RSS and stripped no-plugin size with the bare control. Allow
  20,000,000 ns, 5,000,000 bytes and 2,000,000 bytes respectively.
- Record attributable CPU time and wake count for at least ten minutes.
  Record nonnegative growth in settled bytes over at least eight hours.
  Each must be zero. Exclude OS and host work only with attribution.
- Use p95 framework dispatch only, excluding system service time. Fail above
  10,000 ns. No missed frame may be attributed to the framework.

Exit 1 lists every GB760 violation and links to its record and comparator.
GB761 and exit 2 mean missing, mixed or incomplete evidence. Do not fill
unobserved counters with zeros. The gate consumes measurements, it cannot
authenticate them. A production baseline, host attribution and six-target
receipts remain outstanding in #38. No live runtime pass is implied.

## Short X11 comparison

The [desktop counter job](../../.github/workflows/counter-app.yml)
runs [linux_pair.py](linux_pair.py) on a private Xvfb display. Both
development binaries use identical domain code, presentation callbacks
and pinned toolkit. The bare app invokes ui.app.run directly with no
framework packages. Warm each app once, then alternate launch order
for four pairs. Record first observed nonblank window, size, RSS and
five seconds of process CPU ticks after a click. Close through the WM.
No pixel data leaves the process.

The visible sample includes polling and X11 capture. The CPU ticks
include the toolkit. These short control runs cannot replace presentation
timestamps, 600 seconds idle, worker recovery or eight-hour native traces.

## Fixed dispatch profile

The desktop PR job runs [100,000 requests](dispatch/main.blood) through
admission, handoff, completion, owner validation and drain. Check the
result 5000050000 to ensure the full series executed. This path does not
include the operating system or arbitrary service bodies.

Use Blood 0.0.30 on an idle reference machine with instruction counters.
Build the reviewed reference and candidate separately from the same
workload. Save raw profiles locally because they include absolute paths.

```sh
blood build --dev --frozen dispatch_probe.main -o reference
blood profile --bin ./reference --runs 6 --save ./reference.json --json > control.json
# From the candidate checkout, with the reference files available
blood build --dev --frozen dispatch_probe.main -o candidate
blood profile --bin ./candidate --runs 6 --compare ./reference.json --json > candidate.json
python3 -B bench/runtime/compare.py reference.json candidate.json
```

Keep the compiler exit status as a separate gate. Compare only the
candidate file produced against this exact reference. The comparison
rejects missing counters, a changed workload, elevated load and
inconclusive results. A quiet within-noise result may pass when all
three counters are flat or lower. See [Blood comparison logic](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/compiler/drive/profile/compare.blood#L585).
Run `python3 -B bench/runtime/test_compare.py` for negative controls.

On the M4 Pro, macOS 26.6.2, a same-binary six-run control observed
102,040,158 then 100,809,677 instructions, three heap allocations and
zero buffer copies in each summary. The checksums matched. The host
load flag was set. The wrapper returned GB762. These results are not a
reference approval or a latency percentile.
