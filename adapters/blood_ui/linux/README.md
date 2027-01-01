# Linux counter evidence

The generated presentation supplies WindowHost in main. [desktop.blood](../desktop.blood)
attaches one contract lease for the lifetime of ui.app.run and releases it before
closing the app. The X11 event loop wakes for input. The counter needs no
timer, helper thread or second event pump. For background completions use the
[separate worker probe](../../../examples/probes/blood_ui/) before enabling that capability.

[Generated desktop counter](../../../.github/workflows/counter-app.yml) checks
GB223 without a display with headers present and libwgpu_native.so absent.
After installing the pinned library it runs the original starter through Xvfb,
Openbox and Mesa. The test moves the pointer away between center clicks, waits
for two seconds of stable pixels and requires three distinct frames and clean
window-manager close. Only the increment action changes the displayed count.
The domain tests check arithmetic separately. Pixel differences do not measure
latency or establish Wayland, physical GPU or accessibility support.
