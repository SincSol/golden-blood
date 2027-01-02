# Adapter compatibility

These observations cover specific pinned builds.<br>
Each target remains planned until a complete set of receipts passes review.<br>
A desktop run cannot certify a phone or browser.<br>
The two RaktUI variants have independent dependency roots.<br>
Use the [submission guide](adapters.md) before promoting a row.

Variant | macos | windows | linux | web | ios | android
---|---|---|---|---|---|---
blood-ui | planned | planned | planned | planned | planned | planned
raktui-patched | planned | planned | planned | planned | planned | planned
raktui-plain | planned | planned | planned | planned | planned | planned
zrowui | planned | planned | planned | planned | planned | planned

## Observed runs

Variant | Target | Blood | Host pin | Runner | Evidence
---|---|---|---|---|---
blood-ui | linux | 0.0.30 | [c28f0905](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309) | ubuntu-24.04 Xvfb | [visible input and four paired runs](https://github.com/SincSol/golden-blood/actions/runs/53189282485/job/164710661878)
blood-ui | windows | 0.0.30 | [c28f0905](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309) | windows-2025 offscreen | [worker quit and stale refusal](https://github.com/SincSol/golden-blood/actions/runs/53187533314/job/164705114591)
blood-ui | web | 0.0.30 | [c28f0905](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309) | Chrome 158.0.8127.88 | [hide, show, refresh, zero retired listeners](https://github.com/SincSol/golden-blood/actions/runs/53189667019/job/164711867159)
zrowui | web | 0.0.28 | [82a923a3](https://github.com/StringNick/zrowui/tree/82a923a3f997e45214d17cb4e84adb0e420b96d8) | Chrome 158.0.8127.88 SwiftShader | [Wasm transfers, tab restore and buffer release](https://github.com/SincSol/golden-blood/actions/runs/53196486518/job/164733591482)
raktui-plain | linux | 0.0.28 | [183d93c1](https://github.com/rbaljinder/RaktUI/tree/183d93c1fd254bd9915a28891b3c7313804e04cc) | ubuntu-24.04 Xvfb | [worker wake, stale refusal and separate visible click](https://github.com/SincSol/golden-blood/actions/runs/53196549105/job/164733789062)
raktui-patched | linux | 0.0.28 | [183d93c1](https://github.com/rbaljinder/RaktUI/tree/183d93c1fd254bd9915a28891b3c7313804e04cc) | ubuntu-24.04 Xvfb | [worker wake, stale refusal and separate visible click](https://github.com/SincSol/golden-blood/actions/runs/53196549105/job/164733789476)
raktui-patched | web | 0.0.28 | [183d93c1](https://github.com/rbaljinder/RaktUI/tree/183d93c1fd254bd9915a28891b3c7313804e04cc) | Chrome 158.0.8127.88 SwiftShader | [WebGL2 click, restore, reload and 20 pairs](https://github.com/SincSol/golden-blood/actions/runs/53196112892/job/164732373126)
zrowui | macos | 0.0.29 | [7551bce0](https://github.com/StringNick/zrowui/tree/7551bce07010544c372d83884d40560842f34341) | macos-26 | [native worker update, stale rejection and 20 timed pairs](https://github.com/SincSol/golden-blood/actions/runs/53279368376/job/164998334676)
zrowui | linux | 0.0.29 | [7551bce0](https://github.com/StringNick/zrowui/tree/7551bce07010544c372d83884d40560842f34341) | ubuntu-24.04 Weston | [native worker update, stale rejection and 20 timed pairs](https://github.com/SincSol/golden-blood/actions/runs/53279368376/job/164998334665)
zrowui | windows | 0.0.29 | [7551bce0](https://github.com/StringNick/zrowui/tree/7551bce07010544c372d83884d40560842f34341) | windows-2025 | [native worker update, stale rejection and 20 timed pairs](https://github.com/SincSol/golden-blood/actions/runs/53279368376/job/164998334537)
raktui-plain | windows | 0.0.28 | [183d93c1](https://github.com/rbaljinder/RaktUI/tree/183d93c1fd254bd9915a28891b3c7313804e04cc) | windows-2025 offscreen | [worker increment, cancel and stale refusal](https://github.com/SincSol/golden-blood/actions/runs/53196549105/job/164733789288)
raktui-patched | windows | 0.0.28 | [183d93c1](https://github.com/rbaljinder/RaktUI/tree/183d93c1fd254bd9915a28891b3c7313804e04cc) | windows-2025 offscreen | [worker increment, cancel and stale refusal](https://github.com/SincSol/golden-blood/actions/runs/53196549105/job/164733789321)
blood-ui | macos | 0.0.30 | [c28f0905](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309) | macos-15 arm64 | [menu and quit passed, startup failed](https://github.com/SincSol/golden-blood/actions/runs/53193879866/job/164725262212)
blood-ui | android | 0.0.30 | [c28f0905](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309) | ubuntu-24.04 Android NDK r27d | [unsigned APK and offline timing replay](https://github.com/SincSol/golden-blood/actions/runs/53279141364/job/164997580731)

[Original Linux guard and input](https://github.com/SincSol/golden-blood/actions/runs/53186258805/job/164701113859) and
[the isolated surface trace](https://github.com/SincSol/golden-blood/actions/runs/53187033432/job/164703540010) complement these runs.
The Blood UI Chrome case obtains actual visibility changes by switching tabs. The
input itself is a controlled event delivered to the Wasm surface. The
report reads the surface text and inspects listener cleanup. It does not
measure a GPU-presented frame.

RaktUI used WebDriver input and the toolkit renderer. The attached
browser added 2.8 ms at p95 through WebGL finish. The Linux desktop
samples used one CPU tick for plain and two for patched over two
seconds, each at 100 ticks per second. These are standalone app costs.
RaktUI on Windows exercised offscreen delivery only. The zrowui browser trace
used test font metrics and transferred batches without drawing. It
cannot establish visual parity or frame budgets.

The [short Linux pairs](../bench/results/linux-x64/counter.jsonl) use
the [X11 method](../bench/runtime/#short-x11-comparison). Each row has
a five-second idle interval. All eight reported zero process CPU ticks
at 100 ticks per second. Development bytes increased by 4,888 in every
pair. These are observations, without a certification claim.

Pair | First nonblank detection difference in ms | End RSS difference in bytes
---|---:|---:
0 | 6.124 | -163840
1 | 9.807 | 110592
2 | -8.090 | -16384
3 | 0.317 | -126976

Missing proof includes minimum OS, exact graphics driver, live conformance,
runtime budgets and maintenance commitments. The AppKit menu passed on macOS 15. Its first
run exceeded the added startup limit by 36.729 ms. Unsigned phone libraries are not running apps.
See [iOS](../bench/hosts/ios/) and [Android](../bench/hosts/android/).

## Host evidence boundaries

The three desktop zrowui entries use the independent 0.0.29 candidate.
The [earlier Linux](https://github.com/SincSol/golden-blood/actions/runs/53189588831/job/164711618820)
and [Windows](https://github.com/SincSol/golden-blood/actions/runs/53189588831/job/164711618511)
jobs covered a different 0.0.28 pin and a headless model. Keep those
receipts separate. The new candidate ran the native window loop with
a worker result and rejected a stale wake. The jobs do not record OS
input, minimum versions or exact graphics drivers.

The three runs used the same [revision](https://github.com/SincSol/golden-blood/tree/c45aa6d/bench/hosts/zrowui)
and measured first submission from launch and 240 dispatches per host.
Each row links to all 20 pairs. The last column counts intervals above
16,666,667 ns. The host may acknowledge a frame before it appears.

Target | First p95 bare / attached ns | Dispatch p95 ns | Late bare / attached
---|---:|---:|---:
[macOS](../bench/results/zrowui/macos.json) | 310388792 / 289741166 | 1208 | 125 / 113
[Windows](../bench/results/zrowui/windows.json) | 40742600 / 38350000 | 1000 | 0 / 0
[Linux](../bench/results/zrowui/linux.json) | 6769704 / 6657460 | 781 | 20 / 20

All three PR jobs passed the added-cost checks. The
[post-merge Mac job](https://github.com/SincSol/golden-blood/actions/runs/53281213952/job/165010594883)
then failed startup and pacing at ab4d95c. Keep macOS planned and
[#41](https://github.com/SincSol/golden-blood/issues/41) open.

Target | First p95 bare / attached ns | Dispatch p95 ns | Late bare / attached
---|---:|---:|---:
[macOS main](../bench/results/zrowui/macos-main.json) | 319892125 / 475625209 | 1125 | 127 / 136

The fourth interval after the initial submission was late in 4 bare and
13 attached launches. The other eleven positions together had equal
totals. The PR run had 11 and 6 late fourth intervals respectively.
The same test sources produced opposite outcomes. These observations
locate the change in counts without assigning a cause. Capture host
scheduling and Metal submission times on an isolated Mac before drawing
a conclusion. No sample is removed or substituted for another.

The Android CI job replayed recorded observations. The [API 35
rotation test](../adapters/blood_ui/android/#api-35-emulator) and
[timing samples](../bench/hosts/android/api35.jsonl) came from an
external AVD on macOS. Neither establishes API 28 behavior. The ledger
must not combine a Linux compile with a Mac-hosted emulator to promote
a single tuple. Mobile partner callbacks remain unverified.

## Publication rule

Run `python3 -B bench/hosts/test_compatibility.py` and
`python3 -B bench/hosts/compatibility.py` after reviewing each job and
its source revision. The [ledger](../bench/hosts/compatibility.json)
retains full pins. An absent receipt or a change of identity demotes the
entry. A recorded failure (a kind beginning with `failed-`) blocks
promotion even with all other receipts present. Links identify reviewed
workflow runs. Offline validation checks
structure and the published result, not the contents of a remote log.
Keep only the selected tuple per variant and target in this table.

## Open questions

Which physical devices and OS floors will provide signed-off conformance
and budget evidence? See #38 and #50.
