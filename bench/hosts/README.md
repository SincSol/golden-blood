# M0-02 · Standalone host probes

These are initial build and launch diagnostics on one Mac. No Golden package was present. Do not compare these timings across hosts. The workloads differ, each build has just one observation per cache state, and unrelated compiler probes overlapped parts of this run.

## Observed on macOS arm64

MacBook Pro, M4 Pro, 24 GB, AC power, macOS 26.6.2, Xcode 26.6, macOS SDK 26.5, Apple Clang 21, one Blood worker. [Raw build records](../results/macos-arm64/hosts.jsonl) include exact revisions, compiler IDs, monotonic elapsed nanoseconds, exit status and unstripped development artifact size and digest. Fresh means a new compiler store with dependencies already available locally. Warm means an immediate unchanged rebuild.

Host and upstream entry | Fresh store | Warm | Unstripped bytes | Launch
---|---:|---:|---:|---
[Blood ui](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/examples/smoke.blood#L236) · ui.smoke.main | 17.163 s | 0.852 s | 8,489,920 | Exit 2 with `--frames 20`
[zrowui](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/app/counter_demo/main.blood) · zrowui_counter_demo.main | Failed after 64.125 s | — | — | Blocked by build
[RaktUI](https://github.com/rbaljinder/RaktUI/blob/183d93c1fd254bd9915a28891b3c7313804e04cc/examples/counter/app/main.blood) · counter.main | 15.139 s | 0.362 s | 10,799,696 | Exit 2

Both processes logged failures from the workspace notification service and `IOSurfaceSharedEventAddEventListener`. No confirmed frame or input. The first-party smoke sample returns 2 if its window did not open. The RaktUI exit cause remains UNVERIFIED. Retest in a logged-in graphical session. Process duration to failure would be a misleading startup measure.

zrowui’s [view implementation](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/platform_macos/c/window_view.inc#L110) references types marked for macOS 27. The installed SDK rejected those declarations and [window geometry access](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/platform_macos/c/window.m#L1316). See [compiler diagnostics](../results/macos-arm64/zrowui.txt). Retry with an SDK providing these declarations. A possible upstream request is to guard both sections at compile time with a documented fallback. No upstream changes or contact. This result does not establish a deployment floor.

## Coverage

Each cell identifies how far this investigation got. Build-only means launch failed. No cell yet has interactive, first-frame, ten-minute idle CPU, wake events, memory, energy or stripped-size evidence. Unavailable hardware and unrun browser jobs stay UNVERIFIED. No phone or browser target is inferred from a desktop build.

Host | macOS | Windows | Linux | Web | iOS | Android
---|---|---|---|---|---|---
Blood ui | Build only | No runner | No runner | No Wasm linker | No device | No device
zrowui | SDK error | No runner | No runner | No Wasm linker | No device | No device
RaktUI | Build only | No runner | No runner | No Wasm linker | No device lane | No device lane
BloodUI | Licence hold | Licence hold | Licence hold | Licence hold | Licence hold | Licence hold

## Reproduction

Use a scratch folder outside this repository. Extract the verified macOS arm64 Blood archives into `v30` and `v28` there, with the executable directly under each folder. Clone these release tags into sibling directories. The script refuses a changed host revision or dirty checkout.

Directory | Repository | Tag
---|---|---
blood-src | anomalyco/blood | v0.0.30
blood-28 | anomalyco/blood | v0.0.28
zrowui | StringNick/zrowui | v0.4.1
raktui | rbaljinder/RaktUI | v0.0.3

Set `BASE` to the absolute scratch path. Populate verified partner dependencies using the local official tagged checkout. Leave the partner locks unmodified.

```sh
export BLOOD_PKG_OFFICIAL_REPO="$BASE/blood-28"
export BLOOD_PKG_CACHE="$BASE/pkg28"
for host in zrowui raktui
do
  (cd "$BASE/$host" && "$BASE/v28/blood" pkg fetch) || exit 1
done
python3 bench/hosts/build.py "$BASE"
```

The script writes JSON lines to stdout, keeps each binary and diagnostic log in an isolated directory under BASE and fails if any build fails. Launch binaries from the respective upstream checkout with the arguments above. Terminate only the test process if it outlives the smoke session. Use the [measurement protocol](https://github.com/SincSol/golden-blood/blob/dd26c01038202ce5f4bb817a20ac9e2dc80548f4/docs/research/PERFORMANCE_BASELINE.md) with equivalent counters and controlled machines before drawing performance conclusions.
