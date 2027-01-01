# Portable application guide

The examples use Blood 0.0.30. Desktop CI builds the portable library and runs the workspace tests. The Web job invokes the exported probe in Node. iOS and Android CI check unsigned arm64 outputs. A cross-build does not establish native lifecycle or screen behavior. Keep UI ownership with the selected adapter.

## Start and stop an app

See [the portable entry](../examples/portable/probe.blood). Launch with an owned vector of argument strings. An absent argument returns None. On the owner thread, pass each signal to `golden.advance` and notify listeners only on Changed.

Start moves Cold to Ready. Suspend moves Ready to Suspended. Resume moves Suspended to Ready. Repeating a notification at its destination returns Duplicate. Starting while suspended or suspending or resuming before startup returns Invalid. Close moves any living phase to Stopped. Subsequent Close returns Duplicate and other signals return Stopped. No native handle or callback survives in this state machine.

Run `blood test pkg/golden/lifecycle_tests.blood`. The app supplies its arguments explicitly. The package requests no process or window authority.
