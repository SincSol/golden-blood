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

## Six-target source identity

The [identity check](../../../bench/hosts/logic_digest.py) covers all three
Blood files, including the manifest and restore operation. In filename
order, hash each UTF-8 filename, a zero byte, its unsigned 8-byte big-endian
file size and its unchanged contents. The resulting package SHA-256 at
this revision is
`902fd906cf62c366889d4d232fd0b7e632f81355104f83ea7509bf1015f8897f`.
Desktop and web verify staged bytes against Git. An earlier Windows
checkout had CRLF line endings. Only the shared package now pins LF.
No normalization occurs during measurement.

The [iOS activation](https://github.com/SincSol/golden-blood/actions/runs/53281678575/job/165005640223)
at 46635de and the [Android emulator receipt](https://github.com/SincSol/golden-blood/tree/5847532/adapters/blood_ui/android)
at 5847532 used the same committed package. Compare those repository
snapshots with `verify(committed(revision), committed())` in logic_digest.
This is a source comparison. Those earlier runs did not hash installed
executables or read the staged files back from a device.

The lifecycle evidence alone cannot close M1. Review the
[performance report](../../../bench/results/presentation/) and any
failing host jobs before deciding whether the milestone passes.
