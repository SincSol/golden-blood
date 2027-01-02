# Offline desktop lifecycle

Run `python3 -B bench/hosts/desktop_cycle.py /path/to/blood --live`
from the repository root on a graphical Mac, Windows or Linux host.
Use the clean Blood 0.0.30 checkout pinned in the [job](../../../.github/workflows/desktop-cycle.yml).
The test prints the SHA-256 of the staged counter source. It opens a
real window with no network authority. The driver sends typed messages
through the UI runner, so it requires no cursor access.

The first message reaches one. Retire the lease before hiding the
window. The host must accept hide and show on the same handle. A queued
message from the first lease must fail during suspension and after
restoration. The model must still equal one. Only a fresh lease may
reach two. Close the app and reject one last stale message.

Exit codes 10–13 cover opening and the first update. Codes 14–20 cover
suspension, stale delivery and restoration. Codes 21–25 cover the final
update and close. The test checks native acknowledgement. It cannot
certify scanout, click hit testing or idle budgets. The `--build` mode
checks compilation only and cannot count as a lifecycle pass.
