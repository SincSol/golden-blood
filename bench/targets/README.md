# Cross-build probe

This is an isolated Blood 0.0.30 workspace with an empty lock. It exports one function named `golden_probe` with a fixed i32 result of 42. Only that symbol is declared for FFI. No application, UI, network or filesystem capability is required. Run `blood check --frozen`, `blood lint` and `blood test` here before changing the fixture.

## Web

From the repository root run `python3 -B tools/ci/web.py` with Blood 0.0.30, Node.js and Ubuntu 24.04’s clang-18 and lld-18 on PATH. The script requires LLVM 18.1.3 and checks that Clang can emit wasm32. Use BLOOD_CC and BLOOD_WASM_LD for explicit paths. GB701 indicates a missing tool. GB702 indicates a mismatched version. GB703 indicates a compiler without WebAssembly support.

The job first checks a deliberately missing linker. It compiles the fixture for wasm32-unknown as a library, rejects any import (including a synthetic env.f test), instantiates the result and calls its export. This demonstrates linking and an import-free call in Node. It does not establish browser UI, device or reload support.
