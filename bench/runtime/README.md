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
# Set REFERENCE and CANDIDATE to the two checkout directories.
pair=$(mktemp -d)
cd "$REFERENCE"
blood build --dev --frozen dispatch_probe.main -o "$pair/dispatch"
blood profile --bin "$pair/dispatch" --runs 6 --save "$pair/reference.json" --json > "$pair/control.json"
cd "$CANDIDATE"
blood build --dev --frozen dispatch_probe.main -o "$pair/dispatch"
blood profile --bin "$pair/dispatch" --runs 6 --compare "$pair/reference.json" --json > "$pair/candidate.json"
python3 -B bench/runtime/compare.py "$pair/reference.json" "$pair/candidate.json"
```

Use absolute checkout paths and run each step only after its predecessor
succeeds. Keep the same executable path for both builds. Changing the
binary name produced `baseline_incompatible` and exit 3 on Blood 0.0.30.
Only the disposable executable is replaced. Keep the original receipt
unchanged. Use a new pair directory for every comparison.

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

## Worker retirement

Run `python3 -B bench/runtime/workers.py` on macOS or Linux for a five-second
diagnostic. Use `--seconds 600` for idle or `--seconds 28800` for the full
run with an intermediate idle sample. Keep the machine awake and retain the
JSON output. The longer runs exit nonzero on observed violations. The short
CI job checks the protocol and fails on retained workers. Other readings
are diagnostics until a full observation is available.

The control joins four threads with 32 inputs each. The attached
process fills all 128 slots, rejects one more, runs the same operations and
drains the queue in order. Both require checksum 8256 and block on stdin.
The attached process checks the live pool capacity again after release.
Only the parent sleeps. Compare snapshots before work and after eight seconds
of settling, then again at the end. Strip copies of development binaries
for a size comparison. These are separate from release artifacts.

CPU units are cumulative process counters. Compare deltas on the same machine.
Count context switches as a conservative activity signal. Linux reports the
sum for surviving tasks. Neither that sum nor endpoint thread counts can
identify transient workers or attribute specific wakeups. Retained threads
are flagged even if bare Blood retains them too. Require a scheduler trace
to attribute any excess. Run `python3 -B bench/runtime/test_workers.py`
to verify limit handling. The probe has no device or UI coverage.

On Windows run `pwsh -NoProfile -File bench/runtime/windows_workers.ps1`.
Build both executables first. Start one extra instance of the bare probe.
Record all three ready counts and leave them blocked for eight seconds
before taking the pre-work snapshot. Hold the third process at its ready
marker throughout both bursts. It supplies a no-work control. This separates startup from the first 128 requests.
[An earlier bare run](https://github.com/SincSol/golden-blood/actions/runs/53196486511/job/164733595897)
went from four threads to six. It stopped before reporting the attached
lane. The cause of those extra threads is UNVERIFIED. Collect both final
snapshots before releasing either child or reporting a budget failure.
Require zero additional CPU time during the five-second interval and at
most 5 MB additional working set at both endpoints. Compare
the thread identities inside each child before the burst with the two
snapshots after it ends. Fail on any surviving new thread even if another
thread has left. Only counts, final working set, elapsed milliseconds and
the change in CPU time in 100 ns units enter the log. If the check fails, or if you pass
`-ObserveTail`, keep all three processes blocked for another 60 seconds
and report how many of the unexpected threads still exist. Run the third
workload only after the last observation. Neither a late recovery nor
the no-work control can excuse a failure. The five-second sample cannot
establish wake attribution or long-run memory stability.

## Short macOS window comparison

Build the CLI with `blood build --dev --frozen golden_cli.main -o /path/to/golden`.
Use Blood 0.0.30 and set BLOOD_PKG_OFFICIAL_REPO to its clean tagged
checkout. From the repository root on a graphical Mac, run
`python3 -B bench/runtime/mac_pair.py /path/to/golden --live`.
Keep the desktop stationary and leave the counter alone. Save the eight
JSON lines after the build messages. The driver opens ten windows, one
at a time. Each is a fresh process. Both starters have the same package
lock and counter logic. Only the attached one uses Golden Blood.

One warmup per lane precedes four alternating pairs. After two seconds
[visible.swift](visible.swift) checks for the test PID's normal, onscreen
window at least 480 by 320 points. It never saves titles or pixels. Wait
one more second, read PROC_PIDTASKINFO, wait five seconds, read again,
then require the window still onscreen. Only the launched process is
terminated. This does not test normal close. No click is sent. Keep these
observations separate from the X11 click test and the worker-only soak.

Record raw process CPU counter units, context switches, RSS in bytes and
unstripped development file size. Neither a switch nor a CPU increment
identifies its cause. They include the OS and Blood UI. This short sample
cannot certify zero attributable wakeups or CPU over ten minutes, eight-hour
growth, stripped size or the cost of any one adapter call.

## Ten-minute window probes

Use [Paired window idle](../../.github/workflows/window-idle.yml) for
Windows and Linux. On a graphical Mac, use the same setup as the short
Mac test and run `python3 -B bench/runtime/desktop_idle.py /path/to/golden --live`.
Use `--seconds 28800` for a full eight hours in each lane. The driver
opens one fresh process at a time, bare then attached, checks its window,
allows ten seconds to settle, samples counters, sleeps once, samples again
and verifies the window. It never changes system settings. Do not interact
with the two disposable apps during the test. Size comes from stripped
copies of the development executables. Only unmodified binaries run.

Mac counters come from proc_pid_rusage with RUSAGE_INFO_V0. CPU is the
sum of user and system ticks. Package idle and interrupt wake counts
are distinct and must never be added together. Linux reads CPU ticks
and RSS from the child process stat record. Windows requires a main
window and reports processor time in 100 ns ticks and working set bytes.
Never compare raw CPU ticks across OSes. A ten-minute result cannot
establish eight-hour growth. Process counters alone cannot identify
whether a wake came from the OS, renderer, app or framework.

## Browser and Android idle checks

The browser job builds the same WebAssembly surface as the normal web job.
[The observation](browser_idle.py) opens a separate temporary Chrome profile
per lane. The idle variant of the comparison page leaves the counter open
after the twelfth increment. After 45 seconds of settling, leave the page
untouched for ten minutes. Require an unchanged process tree and a visible
count of twelve before closing. Compare driver and browser tree CPU ticks,
summed RSS and the uncompressed bytes of the two additional modules.
Summed RSS can double-count shared pages. Neither the host process costs
nor this two-launch diagnostic certify a browser memory budget.
Run `python3 -B bench/runtime/test_browser_idle.py` to exercise tree
isolation, PID reuse, a short observation and a counter reset.

On the dedicated API 35 emulator with the two [test packages](../hosts/android/)
already installed, run `python3 -B bench/hosts/android/idle.py`. Require
the original 13 presented frames and a foreground activity. After a
ten-second settling period, read process CPU and RSS on both sides of a
single ten-minute sleep. Check the PID and start time before comparing.
The probe stops each test package after sampling. No signing, installation
or system settings changes occur in the script.

Each new Chrome sample also splits out renderer RSS and reads
proportional set size (PSS) in bytes from Linux smaps_rollup.
PSS apportions shared pages across their mappings. Keep the original
whole-tree RSS alongside it. Never combine these two measures.
Compare the renderer counts across lanes. A different number of
renderers changes the scope. A denied PSS reading makes that aggregate
unavailable. Leave sandbox settings untouched. Only aggregate counters
enter the log.
