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
zrowui | web | 0.0.28 | [82a923a3](https://github.com/StringNick/zrowui/tree/82a923a3f997e45214d17cb4e84adb0e420b96d8) | Node, simulated exports | [compiled ABI and separate turn fixture](https://github.com/SincSol/golden-blood/actions/runs/53187355716/job/164704552315)
raktui-plain | linux | 0.0.28 | [183d93c1](https://github.com/rbaljinder/RaktUI/tree/183d93c1fd254bd9915a28891b3c7313804e04cc) | ubuntu-24.04 Xvfb | [click and close](https://github.com/SincSol/golden-blood/actions/runs/53187767422/job/164705858284)
raktui-patched | linux | 0.0.28 | [183d93c1](https://github.com/rbaljinder/RaktUI/tree/183d93c1fd254bd9915a28891b3c7313804e04cc) | ubuntu-24.04 Xvfb | [click and close](https://github.com/SincSol/golden-blood/actions/runs/53187767422/job/164705858654)
raktui-patched | web | 0.0.28 | [183d93c1](https://github.com/rbaljinder/RaktUI/tree/183d93c1fd254bd9915a28891b3c7313804e04cc) | Node, timer fixture | [compiled page and asset integrity](https://github.com/SincSol/golden-blood/actions/runs/53188125571/job/164707018750)
zrowui | linux | 0.0.28 | [82a923a3](https://github.com/StringNick/zrowui/tree/82a923a3f997e45214d17cb4e84adb0e420b96d8) | ubuntu-24.04 | [WindowSet and queued close, rendering disabled](https://github.com/SincSol/golden-blood/actions/runs/53189588831/job/164711618820)
zrowui | windows | 0.0.28 | [82a923a3](https://github.com/StringNick/zrowui/tree/82a923a3f997e45214d17cb4e84adb0e420b96d8) | windows-2025 | [WindowSet via reduced headless link](https://github.com/SincSol/golden-blood/actions/runs/53189588831/job/164711618511)

[Original Linux guard and input](https://github.com/SincSol/golden-blood/actions/runs/53186258805/job/164701113859) and
[the isolated surface trace](https://github.com/SincSol/golden-blood/actions/runs/53187033432/job/164703540010) complement these runs.
The Chrome case obtains actual visibility changes by switching tabs. The
input itself is a controlled event delivered to the Wasm surface. The
report reads the surface text and inspects listener cleanup. It does not
measure a GPU-presented frame.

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
runtime budgets and maintenance commitments. macOS has local build evidence
only for these integrations. Unsigned phone libraries are not running apps.
See [iOS](../bench/hosts/ios/) and [Android](../bench/hosts/android/).

## Publication rule

Run `python3 -B bench/hosts/test_compatibility.py` and
`python3 -B bench/hosts/compatibility.py` after reviewing each job and
its source revision. The [ledger](../bench/hosts/compatibility.json)
retains full pins. An absent receipt or a change of identity demotes the
entry. Links identify reviewed workflow runs. Offline validation checks
structure and the published result, not the contents of a remote log.
Keep only the selected tuple per variant and target in this table.

## Open questions

Which physical devices and OS floors will provide signed-off conformance
and budget evidence? See #38 and #50.
