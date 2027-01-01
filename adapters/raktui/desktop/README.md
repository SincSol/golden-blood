# One RaktUI root per process

Choose patched for the reference example. It supplies ui via the partner
workspace. Choose plain only in a separate checkout where the lock names
the first-party ui. Neither option belongs in the Golden core workspace.

With Blood 0.0.28 and [RaktUI at 183d93c](https://github.com/rbaljinder/RaktUI/tree/183d93c1fd254bd9915a28891b3c7313804e04cc)
run `python3 -B adapters/raktui/desktop/stage.py /path/to/RaktUI /tmp/new-root patched`.
In that new directory run `blood pkg fetch`, compare the lock with the
source, then `blood build --dev --frozen rk_counter.main -o demo`.
Use a fresh directory per variant. The [workflow](../../../.github/workflows/raktui.yml)
checks both locks, compares logic bytes, clicks and closes on X11.
Both roots passed local Mac checks and development links. A link does
not verify a native window, wake or timing.

The example uses [raktui.run](https://github.com/rbaljinder/RaktUI/blob/183d93c1fd254bd9915a28891b3c7313804e04cc/raktui/core/run.blood#L508).
The [custom-loop recipe](https://github.com/rbaljinder/RaktUI/blob/183d93c1fd254bd9915a28891b3c7313804e04cc/docs/toolkit.md#a-window-of-your-own)
uses Runner.wake_now on the owner, with Theme.ready and Theme.after.
Do not invoke those from a worker.

## Native wake probe

Add `--probe` to the staging command. Keep this test-only C producer out
of app builds. In the new root run `blood pkg fetch`, compare the lock and
logic again, then run the following commands.

```sh
blood check --frozen application/main.blood
blood test --frozen application/main.blood
blood build --dev --frozen rk_counter.main -o trace
./trace --headless-daemon
```

Both variants expose [Opened](https://github.com/rbaljinder/RaktUI/blob/183d93c1fd254bd9915a28891b3c7313804e04cc/raktui/core/run.blood#L420).
Use its shell and scene on the owner. The probe replaces the opaque
`take` step with a bounded [poll_inputs](https://github.com/rbaljinder/RaktUI/blob/183d93c1fd254bd9915a28891b3c7313804e04cc/pkg/ui/window/core.blood#L1461)
batch. Pass ordinary events to Theme.hear. Only the test worker posts
60003. Check its lease, deliver Increment through App.on, invalidate
the scene and call Opened.show. This counter emits no commands.
Never use an event number alone as authority for a service result.

Zero means exactly one increment, then cancellation, detach and rejection
of a real post after close. Code 20 means Unsupported before attaching.
Codes 21–22 indicate a binding error, 23–25 delivery and 26–30 shutdown.
The local M4 Pro built both variants and passed the unopened-owner
controls. Both returned 20. Mac delivery remains UNVERIFIED. The Linux
visible click test uses the normal entry separately. Offscreen delivery
alone cannot establish interactive window support or timing.

An upstream post-poll callback with a revocable wake token would let
`raktui.run` deliver completions without splitting out the poll step.
The isolated probe needs no upstream change. No upstream contact.
