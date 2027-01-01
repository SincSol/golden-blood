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
blood-ui | linux | 0.0.30 | [c28f0905](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309) | ubuntu-24.04 Xvfb | [two settled increments and clean close](https://github.com/SincSol/golden-blood/actions/runs/53186258805/job/164701113859)
blood-ui | windows | 0.0.30 | [c28f0905](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309) | windows-2025 offscreen | [worker quit and stale refusal](https://github.com/SincSol/golden-blood/actions/runs/53187533314/job/164705114591)
blood-ui | web | 0.0.30 | [c28f0905](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309) | Node, simulated page | [real ui.web count and restore](https://github.com/SincSol/golden-blood/actions/runs/53187033432/job/164703540010)
zrowui | web | 0.0.28 | [82a923a3](https://github.com/StringNick/zrowui/tree/82a923a3f997e45214d17cb4e84adb0e420b96d8) | Node, simulated exports | [compiled ABI and separate turn fixture](https://github.com/SincSol/golden-blood/actions/runs/53187355716/job/164704552315)
raktui-plain | linux | 0.0.28 | [183d93c1](https://github.com/rbaljinder/RaktUI/tree/183d93c1fd254bd9915a28891b3c7313804e04cc) | ubuntu-24.04 Xvfb | [click and close](https://github.com/SincSol/golden-blood/actions/runs/53187767422/job/164705858284)
raktui-patched | linux | 0.0.28 | [183d93c1](https://github.com/rbaljinder/RaktUI/tree/183d93c1fd254bd9915a28891b3c7313804e04cc) | ubuntu-24.04 Xvfb | [click and close](https://github.com/SincSol/golden-blood/actions/runs/53187767422/job/164705858654)
raktui-patched | web | 0.0.28 | [183d93c1](https://github.com/rbaljinder/RaktUI/tree/183d93c1fd254bd9915a28891b3c7313804e04cc) | Node, timer fixture | [compiled page and asset integrity](https://github.com/SincSol/golden-blood/actions/runs/53188125571/job/164707018750)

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
