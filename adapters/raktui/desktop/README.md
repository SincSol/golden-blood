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
Do not invoke those from a worker. Request a detachable post-poll callback
from the run owner with one revocable wake token, invalidated before close.
This would preserve native event handling without another loop. No upstream
contact. Until then the run entry handles toolkit input only. Mac and Windows
input, worker delivery and timing are UNVERIFIED.
