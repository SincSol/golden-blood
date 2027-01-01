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
