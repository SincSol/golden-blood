# M0-02 · Standalone host probes

These are standalone measurements on one Mac and Linux CI runners. No Golden package was present. Do not compare these timings across hosts. The workloads differ, the table uses single observations per cache state, and unrelated compiler probes overlapped parts of this run.

## Observed on macOS arm64

MacBook Pro, M4 Pro, 24 GB, AC power, macOS 26.6.2, Xcode 26.6, macOS SDK 26.5, Apple Clang 21, one Blood worker. [Raw build records](../results/macos-arm64/hosts.jsonl) include exact revisions, compiler IDs, monotonic elapsed nanoseconds, exit status and unstripped development artifact size and digest. Fresh means a new compiler store with dependencies already available locally. Warm means an immediate unchanged rebuild.

Host and upstream entry | Fresh store | Warm | Unstripped bytes | Launch
---|---:|---:|---:|---
[Blood ui](https://github.com/anomalyco/blood/blob/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/ui/examples/smoke.blood#L236) · ui.smoke.main | 17.163 s | 0.852 s | 8,489,920 | Exit 2 with `--frames 20`
[zrowui](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/app/counter_demo/main.blood) · zrowui_counter_demo.main | Failed after 64.125 s | — | — | Blocked by build
[RaktUI](https://github.com/rbaljinder/RaktUI/blob/183d93c1fd254bd9915a28891b3c7313804e04cc/examples/counter/app/main.blood) · counter.main | 15.139 s | 0.362 s | 10,799,696 | Exit 2

Both processes logged failures from the workspace notification service and `IOSurfaceSharedEventAddEventListener`. No confirmed frame or input. The first-party smoke sample returns 2 if its window did not open. The RaktUI exit cause remains UNVERIFIED. Retest in a logged-in graphical session. Process duration to failure would be a misleading startup measure.

zrowui’s [view implementation](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/platform_macos/c/window_view.inc#L110) references types marked for macOS 27. The installed SDK rejected those declarations and [window geometry access](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/pkg/platform_macos/c/window.m#L1316). See [compiler diagnostics](../results/macos-arm64/zrowui.txt). Retry with an SDK providing these declarations. A possible upstream request is to guard both sections at compile time with a documented fallback. No upstream changes or contact. This result does not establish a deployment floor.

## Counter observations

The [Linux workflow](../../.github/workflows/counters.yml) runs each licensed host on a separate Ubuntu 24.04 x64 runner. It pins the upstream trees in [build.py](build.py), selects Blood 0.0.30 for ui and 0.0.28 for the other hosts, and uses Clang 19, Mesa, wgpu-native 29.0.1.1 and one Blood worker. [RaktUI's Linux recipe](https://github.com/rbaljinder/RaktUI/blob/183d93c1fd254bd9915a28891b3c7313804e04cc/pkg/ui/package.blood#L46) also needs the D-Bus development library. Each process uses a fresh compiler store after any required dependency fetch. The second build keeps that store and the output path. Compare binary sizes only within the same target and compiler configuration.

[Raw counter records](../results/counters.jsonl) contain nanoseconds except where indicated. Each row names a job or the local macOS run. The table uses the first [complete three-host run](https://github.com/SincSol/golden-blood/actions/runs/53171472033). Earlier successful controls remain in the records. In particular, Blood ui took up to 7.684 s to first observed content in one earlier job. These are development binaries with no stripping step. Individual runs are diagnostic. No rankings or percentiles follow from them.

- The [ui counter example](../../examples/probes/counter.blood) uses the upstream runner and its own UI. Place the file at `pkg/ui/app/counter.blood` in a disposable copy of the pinned Blood source. Build `blood build --dev --frozen ui.app.baseline.main -o /tmp/counter` twice. On this Mac the counter built in 18.366 s and 0.944 s. It exited 2 with `--headless-daemon`. There is no local frame result. This supersedes the smoke sample for counter size.
- [Blood ui on Linux](https://github.com/SincSol/golden-blood/actions/runs/53171472033/job/164654380390) and [RaktUI](https://github.com/SincSol/golden-blood/actions/runs/53171472033/job/164654379958) use isolated Xvfb displays. The [observer](linux.py) measures process launch to detection of a nonuniform window. This includes querying X11 and pixel reads and is only an upper bound for the first visible content. A click at the center must change the stable image after the pointer moves away. Only counts are logged. The test cannot read the semantic value from the changed pixels.
- [zrowui on Linux](https://github.com/SincSol/golden-blood/actions/runs/53171472033/job/164654380266) uses its [upstream headless test](https://github.com/StringNick/zrowui/blob/82a923a3f997e45214d17cb4e84adb0e420b96d8/app/counter_demo/main.blood#L9). It recorded three frames, five actions, 5,456 changed pixels and a final count of zero. The first frame step took 4,389,423 µs. It excludes process launch and includes renderer work. The program exits after verification. No idle interval exists there.
- Idle CPU is 100 × process tick delta ÷ ticks per second ÷ elapsed seconds. Linux RSS comes from the same process at both ends. No input or screenshots occur during the wait. A zero tick delta has limited resolution. It cannot establish zero wakes. PR checks wait ten seconds. Main pushes affecting the fixture and manual dispatches use 600 seconds.

## Ten-minute Linux control

The [main run](https://github.com/SincSol/golden-blood/actions/runs/53172132282) used [b988d9f](https://github.com/SincSol/golden-blood/commit/b988d9f31a1ce09eb18e0c1df3a76fe4a27d0408) with one counter process per runner. Both visible counters changed after the click and stayed alive for the entire idle observation. CPU is a percentage of one logical CPU at 100 ticks per second. RSS values are bytes. The coverage table below retains the earlier ten-second samples.

Host | Seconds | CPU ticks | CPU % | Start RSS | End RSS | Change
---|---:|---:|---:|---:|---:|---:
[Blood ui](https://github.com/SincSol/golden-blood/actions/runs/53172132282/job/164656477585) | 600.000137 | 3 | 0.005000 | 162078720 | 162078720 | 0
[RaktUI](https://github.com/SincSol/golden-blood/actions/runs/53172132282/job/164656477868) | 600.000135 | 206 | 0.343333 | 167997440 | 167997440 | 0

[zrowui](https://github.com/SincSol/golden-blood/actions/runs/53172132282/job/164656477794) completed three headless frames and five clicks, then exited. Its idle CPU and memory remain unmeasured. Do not enter zero for either.

For ADR 0011, keep a separate idle baseline for each host. Repeat with the same renderer and input sequence before and after attachment. These counters include the host and its software rendering work. They contain no Golden code. A single interval cannot establish wake counts, peak memory or absence of growth over eight hours.

## Coverage

All times below are seconds. Build is fresh / unchanged. Size and resident memory are bytes. A dash means the condition in the last column prevented the observation. No unsupported platform is inferred from a missing run.

Host | Target | Build | Interaction | First frame | Idle CPU | RSS | Binary | Limit
---|---|---|---|---|---|---|---:|---
Blood ui | macOS | 18.366 / 0.944 | — | — | — | — | 8531577 | Local open failed
Blood ui | Windows | — | — | — | — | — | — | Only the attachment job ran
Blood ui | Linux | 25.077 / 0.721 | 180 changed bytes | ≤0.681 | 0 ticks / 10 s | 157061120 | 3204152 | Virtual display
Blood ui | Web | — | — | — | — | — | — | Browser counter harness absent
Blood ui | iOS | — | — | — | — | — | — | Device counter absent
Blood ui | Android | — | — | — | — | — | — | Device counter absent
zrowui | macOS | Failed | — | — | — | — | — | SDK 26.5
zrowui | Windows | — | — | — | — | — | — | DirectWrite build block on WindowSet
zrowui | Linux | 54.477 / 1.070 | Five actions | 4.389 step | — | — | 14356608 | Offscreen only
zrowui | Web | — | — | — | — | — | — | Browser counter harness absent
zrowui | iOS | — | — | — | — | — | — | Device counter absent
zrowui | Android | — | — | — | — | — | — | Device counter absent
RaktUI | macOS | 15.139 / 0.362 | — | — | — | — | 10799696 | Local open failed
RaktUI | Windows | — | — | — | — | — | — | No compatible counter job
RaktUI | Linux | 23.000 / 0.849 | 5138 changed bytes | ≤2.484 | 2 ticks / 10 s | 162430976 | 5648192 | Virtual display
RaktUI | Web | — | — | — | — | — | — | Browser counter harness absent
RaktUI | iOS | — | — | — | — | — | — | No verified native recipe
RaktUI | Android | — | — | — | — | — | — | No verified native recipe
BloodUI | macOS | — | — | — | — | — | — | Licence hold
BloodUI | Windows | — | — | — | — | — | — | Licence hold
BloodUI | Linux | — | — | — | — | — | — | Licence hold
BloodUI | Web | — | — | — | — | — | — | Licence hold
BloodUI | iOS | — | — | — | — | — | — | Licence hold
BloodUI | Android | — | — | — | — | — | — | Licence hold

[BloodUI at abb49de](https://github.com/Mail-0/BloodUI/tree/abb49de135d6be92ccf26517632d251e147f651f) has a Unicode licence file. No project licence was established. No code was copied, built or executed.

## Budget interpretation

Every successful unchanged development build here was below 5 s in a single observation. The [bare edit baseline](../../docs/research/PERFORMANCE_BASELINE.md) separately covers check ≤500 ms, test ≤3 s and reload ≤3 s. No adapter pairing exists here to establish ≤100 ms added check or ≤10% rebuild overhead. Keep the full compiler and package pin in each comparison.

Measure zero additional wake-ups and CPU over ten minutes, ≤5 MB additional RSS, no eight-hour growth, ≤2 MB additional stripped size without plugins, ≤20 ms added first frame, ≤10 µs per service call and zero additional missed frames in matched attached runs. These deltas are UNVERIFIED. Desktop software rendering, a single idle interval and a headless frame cannot prove them.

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
